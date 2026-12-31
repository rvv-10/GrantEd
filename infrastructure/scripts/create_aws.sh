#!/usr/bin/env bash
# Creates everything GrantEd needs on AWS. Run it in CloudShell. If it stops, run it again: it keeps
# what's already there. docs/deployment.md has the steps before and after.
#
#   create_aws.sh DOMAIN EMAIL
set -euo pipefail
export AWS_DEFAULT_REGION=eu-west-1 AWS_PAGER=
name=granted

[[ $# -eq 2 ]] || { echo "Usage: create_aws.sh DOMAIN EMAIL"; exit 1; }
domain=$1 email=$2
[[ $domain =~ ^([a-z0-9-]+\.)+[a-z]+$ ]] || { echo "$domain isn't a domain name."; exit 1; }
[[ $email == *@*.* ]] || { echo "$email isn't an email address."; exit 1; }

account=$(aws sts get-caller-identity --query Account --output text)
bucket=$name-backups-$account
tags() { echo "ResourceType=$1,Tags=[{Key=Name,Value=$name}]"; }

echo "1. Emails when a month's use reaches \$5, \$15 and \$25"
# Credits aren't subtracted, so this shows what the server would cost without them.
email_at() {
  printf '{"Notification": {"NotificationType": "ACTUAL", "ComparisonOperator": "GREATER_THAN",
    "Threshold": %s, "ThresholdType": "ABSOLUTE_VALUE"},
    "Subscribers": [{"SubscriptionType": "EMAIL", "Address": "%s"}]}' "$1" "$email"
}
aws budgets describe-budget --account-id "$account" --budget-name $name > /dev/null 2>&1 ||
  aws budgets create-budget --account-id "$account" --budget '{"BudgetName": "'$name'",
    "BudgetType": "COST", "TimeUnit": "MONTHLY", "BudgetLimit": {"Amount": "25", "Unit": "USD"},
    "CostTypes": {"IncludeCredit": false, "IncludeRefund": false}}' \
    --notifications-with-subscribers "[$(email_at 5), $(email_at 15), $(email_at 25)]"

echo "2. A private place for backups"
if ! aws s3api head-bucket --bucket "$bucket" > /dev/null 2>&1; then
  aws s3api create-bucket --bucket "$bucket" \
    --create-bucket-configuration LocationConstraint=$AWS_DEFAULT_REGION > /dev/null
fi
aws s3api put-public-access-block --bucket "$bucket" --public-access-block-configuration \
  BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
aws s3api put-bucket-versioning --bucket "$bucket" --versioning-configuration Status=Enabled
aws s3api put-bucket-lifecycle-configuration --bucket "$bucket" --lifecycle-configuration \
  '{"Rules": [{"ID": "keep-30-days", "Status": "Enabled", "Filter": {},
    "Expiration": {"Days": 30}, "NoncurrentVersionExpiration": {"NoncurrentDays": 30}}]}'

echo "3. What the server may do: be reached by Session Manager, and add a backup"
if ! aws iam get-role --role-name $name > /dev/null 2>&1; then
  aws iam create-role --role-name $name --assume-role-policy-document '{"Version": "2012-10-17",
    "Statement": [{"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"},
    "Action": "sts:AssumeRole"}]}' > /dev/null
fi
if ! aws iam get-instance-profile --instance-profile-name $name > /dev/null 2>&1; then
  aws iam create-instance-profile --instance-profile-name $name > /dev/null
  aws iam add-role-to-instance-profile --instance-profile-name $name --role-name $name
fi
aws iam attach-role-policy --role-name $name \
  --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam put-role-policy --role-name $name --policy-name add-backups --policy-document '{
  "Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Action": "s3:PutObject",
  "Resource": "arn:aws:s3:::'"$bucket"'/*"}]}'

echo "4. The firewall: only the web's two ports are open"
group=$(aws ec2 describe-security-groups --filters "Name=group-name,Values=$name" \
  --query 'SecurityGroups[0].GroupId' --output text)
if [[ $group == None ]]; then
  group=$(aws ec2 create-security-group --group-name $name --description 'GrantEd website' \
    --query GroupId --output text)
  aws ec2 authorize-security-group-ingress --group-id "$group" --ip-permissions \
    'IpProtocol=tcp,FromPort=80,ToPort=80,IpRanges=[{CidrIp=0.0.0.0/0}]' \
    'IpProtocol=tcp,FromPort=443,ToPort=443,IpRanges=[{CidrIp=0.0.0.0/0}]' \
    'IpProtocol=udp,FromPort=443,ToPort=443,IpRanges=[{CidrIp=0.0.0.0/0}]' > /dev/null
fi

echo "5. The server"
image=$(aws ssm get-parameter --query Parameter.Value --output text --name \
  /aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id)
first_start="#!/bin/bash
git clone --quiet https://github.com/rvv-10/GrantEd /opt/granted &&
  /opt/granted/infrastructure/scripts/setup.sh $domain $bucket"
# CpuCredits=standard: when it's busy it slows down. AWS's default would charge extra instead.
# HttpTokens and the hop limit keep the server's role out of the containers' reach.
launch() {
  aws ec2 run-instances --image-id "$image" --instance-type t3.micro \
    --credit-specification CpuCredits=standard --security-group-ids "$group" \
    --iam-instance-profile Name=$name --user-data "$first_start" \
    --metadata-options HttpTokens=required,HttpPutResponseHopLimit=1 \
    --block-device-mappings \
    'DeviceName=/dev/sda1,Ebs={VolumeSize=20,VolumeType=gp3,Encrypted=true,DeleteOnTermination=true}' \
    --tag-specifications "$(tags instance)" "$(tags volume)" \
    --query 'Instances[0].InstanceId' --output text
}
server=$(aws ec2 describe-instances --query 'Reservations[].Instances[].InstanceId' --output text \
  --filters "Name=tag:Name,Values=$name" \
  'Name=instance-state-name,Values=pending,running,stopping,stopped')
if [[ -z $server ]]; then
  # A new role takes a few seconds to be known everywhere, so the first try can fail.
  for wait in 5 10 20 0; do
    if server=$(launch); then break; fi
    [[ $wait -gt 0 ]] || { echo "AWS didn't start the server. The message above says why."; exit 1; }
    sleep "$wait"
  done
fi
aws ec2 wait instance-running --instance-ids "$server"

echo "6. An address that stays the same"
found=$(aws ec2 describe-addresses --filters "Name=tag:Name,Values=$name" \
  --query 'Addresses[0].[PublicIp,AllocationId]' --output text)
if [[ $found == None* ]]; then
  found=$(aws ec2 allocate-address --domain vpc --tag-specifications "$(tags elastic-ip)" \
    --query '[PublicIp,AllocationId]' --output text)
fi
read -r address allocation <<< "$found"
aws ec2 associate-address --instance-id "$server" --allocation-id "$allocation" > /dev/null

echo "7. Emails if the server stops answering, or sends far too much"
topic=$(aws sns create-topic --name $name --query TopicArn --output text)
aws sns subscribe --topic-arn "$topic" --protocol email --notification-endpoint "$email" > /dev/null
alarm() {  # NAME METRIC STATISTIC COMPARISON THRESHOLD PERIOD ACTION...
  aws cloudwatch put-metric-alarm --alarm-name "$name-$1" --namespace AWS/EC2 --metric-name "$2" \
    --dimensions "Name=InstanceId,Value=$server" --statistic "$3" --comparison-operator "$4" \
    --threshold "$5" --period "$6" --evaluation-periods 2 --alarm-actions "${@:7}"
}
# If AWS's own machine fails, move the server to another one.
alarm machine StatusCheckFailed_System Minimum GreaterThanThreshold 0 60 \
  "arn:aws:automate:$AWS_DEFAULT_REGION:ec2:recover" "$topic"
alarm server StatusCheckFailed_Instance Minimum GreaterThanThreshold 0 300 "$topic"
# AWS charges for what the server sends, after 100 GB a month. 2 GB is about 5,000 first visits, so
# this much in 15 minutes, twice, means something is wrong.
alarm traffic NetworkOut Sum GreaterThanThreshold 2000000000 900 "$topic"
alarm busy CPUCreditBalance Average LessThanThreshold 20 300 "$topic"

cat << END

Done. The server is $server.

Now, at name.com, add an A record for $domain that points to:

    $address

Then confirm the email from AWS Notifications, and carry on in docs/deployment.md.
END

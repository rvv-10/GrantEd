/** The words on the How it works page. */
export const ASKED = [
  {
    what: 'Your college and course',
    why: 'Where and what you study, at what level, full-time or part-time, and whether it’s your first year.',
  },
  {
    what: 'Where you normally live',
    why: 'Some schemes, like SUSI, have rules about it.',
  },
  {
    what: 'What your household earns',
    why: 'A range is enough. Many schemes have an income limit.',
  },
  {
    what: 'Who pays your rent, if you rent',
    why: 'Whoever pays may be able to claim tax back.',
  },
  {
    what: 'Whether a disability affects your study',
    why: 'Only if you’d like to say. You never need to tell us what it is.',
  },
]

export const PROMISES = [
  { sign: 'shield', text: 'We never keep a copy' },
  { sign: 'card', text: 'No PPS or bank details' },
  { sign: 'skip', text: 'Skip any question' },
  { sign: 'desk', text: 'The provider decides' },
] as const

export const OUTCOMES = [
  {
    outcome: 'yes',
    title: 'Looks like a fit',
    text: 'Your answers match the rules we can check.',
  },
  {
    outcome: 'maybe',
    title: 'Could fit',
    text: 'Something is still open: a question you skipped, or a detail only the provider can check.',
  },
  {
    outcome: 'no',
    title: 'Didn’t match',
    text: 'At least one rule doesn’t fit. We show you which one, so you’re never left wondering.',
  },
] as const

/** An example of a reason. A test checks that the quote is still in the scheme's record. */
export const RENT_RULE = {
  reason: 'You pay the rent yourself.',
  quote:
    'The Rent Tax Credit is available where you pay rent in respect of your principal private residence.',
  source: 'Revenue: Rent Tax Credit, property used as principal private residence',
}

export const NEXT_STEPS = [
  {
    title: 'Start with what’s open now',
    text: 'Your results put those first, with the closing date where there is one.',
  },
  {
    title: 'Get your documents together',
    text: 'If the provider says what it needs, you’ll find the list on the scheme’s page.',
  },
  {
    title: 'Apply on the official site',
    text: 'We link you straight to it. The provider makes the decision, not GrantEd.',
  },
  {
    title: 'Stuck? Ask your college',
    text: 'Its access or student services office can help, and it’s the place to ask about hardship funds.',
  },
]

export const QUESTIONS = [
  {
    title: 'If I match, will I definitely get the money?',
    text: 'No. A match means it’s worth applying. Only the provider can decide, and some schemes also choose between the people who qualify.',
  },
  {
    title: 'Does this cover Northern Ireland?',
    text: 'Not yet. For now, GrantEd covers support for students in the Republic. If you’re from the North, start with Student Finance NI.',
  },
  {
    title: 'What if everything I match has closed?',
    text: 'Look at the scheme’s page first. Some, like SUSI, still take certain late applications. Hardship funds and tax relief don’t follow the same dates, so check those too.',
  },
  {
    title: 'Will my answers still be here tomorrow?',
    text: 'Only if you ask. Closing the tab clears them, unless you choose “Save for later” while you’re answering. Then this browser keeps them for 30 days. GrantEd never has a copy.',
  },
  {
    title: 'How do I know the information is right?',
    text: 'Every rule, amount and date links to an official page, and each scheme shows when we last checked it. Always read the official page before you apply.',
  },
]

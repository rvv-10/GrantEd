/** Facts that the privacy notice and the first screen of the questions share. */

/** Change it when the notice changes. Everyone then sees the first screen again. */
export const NOTICE_DATE = '2026-12-31'

/**
 * Who is responsible for GrantEd, and how to reach them. The law says a student must be told (GDPR
 * Article 13(1)(a)), so nothing may be published while either is null: a backend test checks.
 */
export const CONTROLLER: { name: string | null; email: string | null } = { name: null, email: null }

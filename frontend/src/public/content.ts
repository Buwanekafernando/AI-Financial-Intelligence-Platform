type Page = {
  label: string
  title: string
  description: string
  sections: [string, string][]
}

export const pages: Record<string, Page> = {
  business: {
    label: 'Business',
    title: 'See where profit and cash part ways.',
    description: 'Sign in to view your business memberships. These reporting tools are implemented in the Fintrix backend. The connected reporting interface is still in development.',
    sections: [
      ['Income statement', 'Start with sales and follow costs through gross, operating and net profit. A profitable sale can still be waiting for payment.'],
      ['Balance sheet', 'See what the business owns and owes at the reporting date. Unpaid customer invoices can sit in receivables instead of cash.'],
      ['Cash flow statement', 'Follow cash from opening to closing balance through operations, investing, financing and exchange effects. Closing cash is a statement figure, not a live bank balance.'],
      ['Financial ratios and history', 'Compare approved periods and inspect measures such as net margin and the current ratio. An undefined ratio stays unavailable even when other measures can be calculated.'],
      ['Reconciliation and approvals', 'Check that closing cash agrees across statements. Submit a revision for review. Owners and administrators can approve or reject it. Corrections to approved amounts require a new revision.'],
      ['Evidence and collaboration', 'Trace results to their source revisions. Analysts can prepare statements while viewers have read-only access. Each business has its own membership roles.'],
    ],
  },
  personal: {
    label: 'Personal',
    title: 'Plan for the month ahead.',
    description: 'Planned for a future release. Personal workspaces are unavailable today. The goal is to keep household finances separate from business records.',
    sections: [
      ['Income and expenses', 'See what came in and what you spent, keeping transfers between your own accounts out of spending.'],
      ['Monthly budgets', 'Compare planned spending with actual costs by category.'],
      ['Savings goals', 'Set money aside for a specific goal and follow progress over time.'],
      ['Recurring payments', 'See upcoming bills and subscriptions before the next payday.'],
      ['Loans and debts', 'Separate interest costs from repayments that reduce the amount owed.'],
      ['Net worth', 'Compare the value of your assets with outstanding debts to see what remains.'],
    ],
  },
  features: {
    label: 'Features',
    title: 'What you can explore today.',
    description: 'See which parts of Fintrix you can try on this site, which reporting tools are built and what is still planned.',
    sections: [
      ['Available on this website', 'Explore a fictional business example, switch between financial measures and learn how reporting works. No account is needed.'],
      ['Built into the backend', 'Financial statements, validation, reconciliation, approvals, historical comparisons and 20 deterministic metrics are implemented. The public site does not connect to these services.'],
      ['Planned · Personal finance', 'Household spending, budgets and savings goals are planned for a separate workspace.'],
      ['Planned · Document intelligence', 'Extract suggested figures from financial documents for human review before submission.'],
      ['Planned · Forecasting and anomaly detection', 'Estimate future revenue and expenses separately from actual results and flag unusual changes for investigation.'],
      ['Planned · AI executive insights', 'Explain changes in approved figures with references to the reporting periods and underlying statements.'],
      ['Planned · Conversational AI assistant', 'Use retrieval-augmented generation (financial RAG) to find authorized evidence and cite it in answers. Financial calculations would stay in deterministic services.'],
    ],
  },
  about: {
    label: 'About',
    title: 'Financial clarity for everyday decisions.',
    description: 'Fintrix is a financial management product by Ceytrix. Our mission is to help small and medium businesses and individuals understand the figures behind their decisions.',
    sections: [
      ['Starting with businesses', 'Owners need to know why cash changed. Accountants need to see exactly which records support that answer. We are building a reporting workflow for both.'],
      ['Making numbers understandable', 'A margin means more when you can see the profit, revenue and period behind it. We aim to make those details easy to check.'],
      ['Looking ahead', 'We plan to bring the same clarity to household budgets, savings and debt through a separate personal experience.'],
    ],
  },
  privacy: {
    label: 'Privacy',
    title: 'What this site uses.',
    description: 'This technical overview of the public website awaits legal and operational review. A complete privacy policy is still pending.',
    sections: [
      ['Your preferences', 'The browser stores your appearance choice locally under fintrix.theme so it can be restored on your next visit. Choose System to follow your device or clear site data to remove the entry.'],
      ['Accounts and examples', 'Registration and sign-in send your email and password to Fintrix. The backend stores an email and password hash. Your access token stays in page memory. The homepage uses fictional figures.'],
      ['Pending review', 'Hosting logs, service providers, retention periods, deletion procedures and a contact channel for privacy requests still need confirmation before launch.'],
    ],
  },
  security: {
    label: 'Security',
    title: 'How reporting access works.',
    description: 'Sign-in connects to the business backend. Access tokens expire after 15 minutes. Signing out clears this browser session but cannot revoke a token on the server.',
    sections: [
      ['Business access', 'The backend checks membership and role for business operations. A viewer can read records but cannot approve a statement.'],
      ['Statement integrity', 'Approved amounts are preserved. Changes use revisions, and financial workflow events are recorded for review.'],
      ['Pending review', 'Account recovery, deployment controls and incident reporting procedures require operational review. Public policy wording also needs legal review. No certification or compliance claim is made.'],
    ],
  },
}

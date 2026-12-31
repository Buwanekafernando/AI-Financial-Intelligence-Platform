# Statement workflow

Owners, admins and analysts create and edit drafts, run explicit validation, submit and create correction revisions. Members including viewers can read financial content and metrics. Owners and admins can reject or approve, view audits and close periods. Self-approval is allowed and attributed. Only owners may reopen a period.

1. Create a draft with zero or more structurally valid lines. Include version=1 on the first change. Reload on HTTP 409. Each draft edit increments version.
2. Validate. Complete mandatory components and reconcile every reported subtotal, assets against liabilities plus equity, and opening cash plus movements and FX against closing cash. The exact tolerance is zero. Negative equity, operating losses, negative working capital, missing counterpart and continuity discrepancies are warnings.
3. Submit the reviewed version. Missing or unreconciled components block submission. A mismatch against the other cash statement may reach review so that linked corrections can be submitted separately. Approval always revalidates and blocks any mismatch against the proposed approved set.
4. Approve a submitted revision or reject with a reason. Submitted contents are frozen. Batch approval checks all candidates before replacement. The prior approval stays current until the whole replacement transaction commits.
5. Rejected and approved revisions remain immutable. Create a draft copy from the latest revision. A rejected correction can be followed by another correction, retaining its lineage. Only a controlled transition to superseded changes the former approval.
6. Close only after pending work is resolved. Closed periods permit reads. Owners can reopen with a nonempty reason. Reopening records an audit event and never changes approved contents. Corrections always require a new revision.

Financial periods use inclusive dates. Freeze dates after the first statement and business currency after the first business statement. Report balance sheets as of period end. Historical reads by revision retain component values. Default analytics resolve current approvals each time.

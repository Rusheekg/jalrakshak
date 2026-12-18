// JalRakshak ticket permissions.
// Cedar is default-deny: only the manager permit below allows anything.
// Resident confirming a ticket therefore evaluates to DENY — show that
// exact evaluation in the demo terminal; do not just show this file.
permit (
    principal == Role::"manager",
    action == Action::"confirmTicket",
    resource
);

permit (
    principal,
    action == Action::"viewDashboard",
    resource
) when { principal == Role::"manager" || principal == Role::"resident" };

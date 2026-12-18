// JalRakshak ticket permissions.
// Cedar is default-deny: only the manager permit below allows anything.
// Resident confirming a ticket therefore evaluates to DENY.
permit (
    principal == Role::"manager",
    action == Action::"confirmTicket",
    resource
);

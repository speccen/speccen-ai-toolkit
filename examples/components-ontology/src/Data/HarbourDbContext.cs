using Microsoft.EntityFrameworkCore;

namespace HarbourEvents.Data;

public class HarbourDbContext : DbContext
{
    public DbSet<Booking> Bookings { get; set; } = null!;
    public DbSet<BookingLine> BookingLines { get; set; } = null!;
    public DbSet<WaitlistEntry> WaitlistEntries { get; set; } = null!;
    public DbSet<SeatAssignment> SeatAssignments { get; set; } = null!;
    public DbSet<CheckIn> CheckIns { get; set; } = null!;
    public DbSet<Event> Events { get; set; } = null!;
    public DbSet<Session> Sessions { get; set; } = null!;
    public DbSet<TicketType> TicketTypes { get; set; } = null!;
    public DbSet<Seat> Seats { get; set; } = null!;
    public DbSet<Speaker> Speakers { get; set; } = null!;
    public DbSet<Invoice> Invoices { get; set; } = null!;
    public DbSet<InvoiceLine> InvoiceLines { get; set; } = null!;
    public DbSet<Payment> Payments { get; set; } = null!;
    public DbSet<Refund> Refunds { get; set; } = null!;
    public DbSet<Person> People { get; set; } = null!;

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.HasDefaultSchema("core");
        modelBuilder.ApplyConfigurationsFromAssembly(typeof(HarbourDbContext).Assembly);
        // Mapped by hand in PascalCase: matches billing.refund on case only (inferred).
        modelBuilder.Entity<Refund>().ToTable("Refund", "billing");
    }
}

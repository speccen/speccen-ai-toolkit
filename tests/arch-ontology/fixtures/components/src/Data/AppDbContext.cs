using Microsoft.EntityFrameworkCore;

namespace Fixture.Data;

public class AppDbContext : DbContext
{
    public DbSet<Venue> Venues { get; set; }
    public DbSet<Room> Rooms { get; set; }
    public DbSet<Booking> Bookings { get; set; }
    public DbSet<Ticket> Tickets { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.HasDefaultSchema("app");
        modelBuilder.ApplyConfiguration(new VenueConfiguration());
        modelBuilder.Entity<Booking>().ToTable("Booking", "sales");
    }
}

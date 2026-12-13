using System.ComponentModel.DataAnnotations.Schema;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace Fixture.Data;

public class Venue
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
    [Column("capacity_total")]
    public int Capacity { get; set; }
    public List<Room> Rooms { get; set; } = new();
}

public class VenueConfiguration : IEntityTypeConfiguration<Venue>
{
    public void Configure(EntityTypeBuilder<Venue> builder)
    {
        builder.ToTable("venue", "venues");
    }
}

[Table("room", Schema = "venues")]
public class Room
{
    public int VenueId { get; set; }
}

public class Booking
{
    public int Id { get; set; }
}

public class Ticket
{
    public int BookingId { get; set; }
}

public class Odd
{
    public void Touch() { }
}

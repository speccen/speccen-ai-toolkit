using System.ComponentModel.DataAnnotations.Schema;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;

namespace HarbourEvents.Data;

public class Booking
{
    public long Id { get; set; }
    public long EventId { get; set; }
    public long PersonId { get; set; }
    public string StatusCode { get; set; } = "";
    public string Reference { get; set; } = "";
    [Column("booked_at")]
    public DateTimeOffset BookedAt { get; set; }
    public List<BookingLine> Lines { get; set; } = new();
}
public class BookingLine { public long Id { get; set; } public long BookingId { get; set; } public Booking? Booking { get; set; } public int Quantity { get; set; } public decimal UnitPrice { get; set; } }
public class WaitlistEntry { public long Id { get; set; } public long EventId { get; set; } public long PersonId { get; set; } }
public class SeatAssignment { public long BookingLineId { get; set; } public long SeatId { get; set; } }

[Table("check_in", Schema = "booking")]
public class CheckIn { public long Id { get; set; } public long BookingId { get; set; } public long SessionId { get; set; } }

public class Event { public long Id { get; set; } public string StatusCode { get; set; } = ""; }
public class Session { public long Id { get; set; } public string Title { get; set; } = ""; public DateTimeOffset StartsAt { get; set; } }
public class TicketType { public long Id { get; set; } public long EventId { get; set; } public decimal Price { get; set; } }
public class Seat { public long Id { get; set; } public bool Accessible { get; set; } }

// No mapping and no snapshot entry: the table name comes from the DbSet name by convention (inferred).
public class Speaker { public long SessionId { get; set; } public long PersonId { get; set; } }

public class Invoice { public long Id { get; set; } public long BookingId { get; set; } public string Number { get; set; } = ""; public DateOnly IssuedOn { get; set; } public decimal Total { get; set; } public List<InvoiceLine> Lines { get; set; } = new(); }
public class InvoiceLine { public long InvoiceId { get; set; } public Invoice? Invoice { get; set; } public int LineNo { get; set; } public string Description { get; set; } = ""; public decimal Amount { get; set; } }
public class Payment { public long Id { get; set; } public long InvoiceId { get; set; } public decimal Amount { get; set; } public string ProviderRef { get; set; } = ""; }
public class Refund { public long Id { get; set; } public long PaymentId { get; set; } public decimal Amount { get; set; } public string Reason { get; set; } = ""; }
public class Person { public long Id { get; set; } }

public class PersonConfiguration : IEntityTypeConfiguration<Person>
{
    public void Configure(EntityTypeBuilder<Person> builder)
    {
        builder.ToTable("person", "core");
    }
}

using System.ComponentModel.DataAnnotations;
using System.Text.Json.Serialization;

namespace HarbourEvents.Contracts;

/// <summary>A request to book tickets of one event for one person.</summary>
public record BookRequest(long EventId, long PersonId, [property: Range(1, 10)] int Quantity);

/// <summary>A booking as the API returns it.</summary>
public class BookingDto
{
    public long Id { get; init; }

    /// <summary>The reference printed on the tickets.</summary>
    [Required]
    [MaxLength(20)]
    [JsonPropertyName("ref")]
    public required string Reference { get; init; }

    public BookingStatus Status { get; init; } = BookingStatus.Pending;

    public DateTimeOffset BookedAt { get; init; }

    public List<BookingLineDto> Lines { get; init; } = new();

    public decimal Total => Lines.Sum(l => l.Quantity * l.UnitPrice);
}

public class BookingLineDto
{
    public long TicketTypeId { get; init; }

    [Range(1, 10)]
    public int Quantity { get; init; }

    public decimal UnitPrice { get; init; }
}

public enum BookingStatus
{
    Pending = 0,
    Confirmed = 1,
    Cancelled = 9,
}

public class NoSeatsLeftException : Exception
{
}

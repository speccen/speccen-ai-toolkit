using System.ComponentModel.DataAnnotations;
using System.Text.Json.Serialization;

namespace Fixture.Contracts;

/// <summary>What a client sends to book tickets.</summary>
public record BookingRequest(int EventId, [property: Range(1, 10)] int Quantity, string? Note = null);

/// <summary>
/// A booking as returned to clients.
/// </summary>
public class BookingDto
{
    public int Id { get; init; }

    [Required]
    [MaxLength(20)]
    [JsonPropertyName("ref")]
    public required string Reference { get; set; }

    public BookingStatus Status { get; set; } = BookingStatus.Open;

    public List<BookingLineDto> Lines { get; set; } = new();

    public string? Comment { get; set; }

    public int LineCount => Lines.Count;
}

public class BookingLineDto
{
    public int Quantity { get; set; }
    public decimal UnitPrice { get; set; }
}

public enum BookingStatus
{
    Open,
    Confirmed = 2,
    Cancelled = 9,
}

public class VenueDto
{
    public int Id { get; set; }
    public string Name { get; set; } = "";
}

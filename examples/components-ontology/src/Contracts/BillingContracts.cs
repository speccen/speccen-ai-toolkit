using System.ComponentModel.DataAnnotations;

namespace HarbourEvents.Contracts;

public class InvoiceDto
{
    public long Id { get; set; }

    [Required]
    [MaxLength(30)]
    public string Number { get; set; } = "";

    public DateOnly IssuedOn { get; set; }

    public decimal Total { get; set; }

    public List<InvoiceLineDto> Lines { get; set; } = new();
}

public class InvoiceLineDto
{
    public int LineNo { get; set; }

    [MaxLength(200)]
    public string Description { get; set; } = "";

    public decimal Amount { get; set; }
}

/// <summary>A payment to record against an invoice.</summary>
public record PaymentRequest(long InvoiceId, [property: Range(0.01, 100000)] decimal Amount, [property: MaxLength(20)] string MethodCode);

public record RefundRequest(long PaymentId, decimal Amount, [property: Required] string Reason);

public class PaymentReceipt
{
    public required string ProviderRef { get; init; }

    public DateTimeOffset PaidAt { get; init; }
}

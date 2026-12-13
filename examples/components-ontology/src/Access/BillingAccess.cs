using HarbourEvents.Contracts;
using HarbourEvents.Data;

namespace HarbourEvents.Access;

public interface IBillingAccess
{
    Task<InvoiceDto> CreateInvoice(long bookingId, IReadOnlyList<BookingLineDto> lines, DateOnly issuedOn);
    Task AddPayment(PaymentRequest request, PaymentReceipt receipt);
    Task AddRefund(RefundRequest request);
}

public class BillingAccess : IBillingAccess
{
    private readonly HarbourDbContext _db;

    public BillingAccess(HarbourDbContext db)
    {
        _db = db;
    }

    public async Task<InvoiceDto> CreateInvoice(long bookingId, IReadOnlyList<BookingLineDto> lines, DateOnly issuedOn)
    {
        var invoice = new Invoice { BookingId = bookingId, IssuedOn = issuedOn };
        _db.Invoices.Add(invoice);
        _db.InvoiceLines.AddRange(lines.Select((l, i) => new InvoiceLine { Invoice = invoice, LineNo = i + 1 }));
        await _db.SaveChangesAsync();
        return new InvoiceDto { Id = invoice.Id, Number = invoice.Number, IssuedOn = invoice.IssuedOn };
    }

    public async Task AddPayment(PaymentRequest request, PaymentReceipt receipt)
    {
        _db.Payments.Add(new Payment { InvoiceId = request.InvoiceId, Amount = request.Amount, ProviderRef = receipt.ProviderRef });
        await _db.SaveChangesAsync();
    }

    public async Task AddRefund(RefundRequest request)
    {
        _db.Refunds.Add(new Refund { PaymentId = request.PaymentId, Amount = request.Amount, Reason = request.Reason });
        await _db.SaveChangesAsync();
    }
}

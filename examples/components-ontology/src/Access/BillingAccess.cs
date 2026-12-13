using HarbourEvents.Data;

namespace HarbourEvents.Access;

public interface IBillingAccess
{
    Task<long> CreateInvoice(long bookingId, IReadOnlyList<object> lines, DateOnly issuedOn);
    Task AddPayment(long invoiceId, decimal amount, string providerRef);
    Task AddRefund(long paymentId, decimal amount, string reason);
}

public class BillingAccess : IBillingAccess
{
    private readonly HarbourDbContext _db;

    public BillingAccess(HarbourDbContext db)
    {
        _db = db;
    }

    public async Task<long> CreateInvoice(long bookingId, IReadOnlyList<object> lines, DateOnly issuedOn)
    {
        var invoice = new Invoice { BookingId = bookingId, IssuedOn = issuedOn };
        _db.Invoices.Add(invoice);
        _db.InvoiceLines.AddRange(lines.Select((l, i) => new InvoiceLine { Invoice = invoice, LineNo = i + 1 }));
        await _db.SaveChangesAsync();
        return invoice.Id;
    }

    public async Task AddPayment(long invoiceId, decimal amount, string providerRef)
    {
        _db.Payments.Add(new Payment { InvoiceId = invoiceId, Amount = amount, ProviderRef = providerRef });
        await _db.SaveChangesAsync();
    }

    public async Task AddRefund(long paymentId, decimal amount, string reason)
    {
        _db.Refunds.Add(new Refund { PaymentId = paymentId, Amount = amount, Reason = reason });
        await _db.SaveChangesAsync();
    }
}

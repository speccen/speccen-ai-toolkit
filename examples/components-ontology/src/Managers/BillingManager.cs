using HarbourEvents.Access;
using HarbourEvents.Engines;

namespace HarbourEvents.Managers;

public interface IBillingManager
{
    Task Invoice(long bookingId);
    Task RecordPayment(long invoiceId, decimal amount);
    Task Refund(long paymentId, decimal amount, string reason);
}

public class BillingManager : IBillingManager
{
    private readonly IInvoicingEngine _invoicing;
    private readonly IBillingAccess _billing;
    private readonly IPaymentGatewayAccess _gateway;
    private readonly IMailAccess _mail;

    public BillingManager(IInvoicingEngine invoicing, IBillingAccess billing, IPaymentGatewayAccess gateway, IMailAccess mail)
    {
        _invoicing = invoicing;
        _billing = billing;
        _gateway = gateway;
        _mail = mail;
    }

    public async Task Invoice(long bookingId)
    {
        var invoiceId = await _invoicing.Compose(bookingId);
        await _mail.SendInvoice(invoiceId);
    }

    public async Task RecordPayment(long invoiceId, decimal amount)
    {
        var reference = await _gateway.Capture(invoiceId, amount);
        await _billing.AddPayment(invoiceId, amount, reference);
    }

    public async Task Refund(long paymentId, decimal amount, string reason)
    {
        await _gateway.Refund(paymentId, amount);
        await _billing.AddRefund(paymentId, amount, reason);
    }
}

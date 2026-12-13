using HarbourEvents.Access;
using HarbourEvents.Contracts;
using HarbourEvents.Engines;

namespace HarbourEvents.Managers;

public interface IBillingManager
{
    Task Invoice(long bookingId);
    Task<PaymentReceipt> RecordPayment(PaymentRequest request);
    Task Refund(RefundRequest request);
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
        var invoice = await _invoicing.Compose(bookingId);
        await _mail.SendInvoice(invoice);
    }

    public async Task<PaymentReceipt> RecordPayment(PaymentRequest request)
    {
        var receipt = await _gateway.Capture(request);
        await _billing.AddPayment(request, receipt);
        return receipt;
    }

    public async Task Refund(RefundRequest request)
    {
        await _gateway.Refund(request);
        await _billing.AddRefund(request);
    }
}

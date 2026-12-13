using HarbourEvents.Contracts;

namespace HarbourEvents.Access;

public interface IPaymentGatewayAccess
{
    Task<PaymentReceipt> Capture(PaymentRequest request);
    Task Refund(RefundRequest request);
}

// Not registered as a service: BillingManager's dependency resolves to its only implementer (inferred).
public class PaymentGatewayAccess : IPaymentGatewayAccess
{
    private readonly HttpClient _http;

    public PaymentGatewayAccess(IHttpClientFactory factory)
    {
        _http = factory.CreateClient("PaymentGateway");
    }

    public async Task<PaymentReceipt> Capture(PaymentRequest request)
    {
        var response = await _http.PostAsync($"captures/{request.InvoiceId}", null);
        return new PaymentReceipt { ProviderRef = await response.Content.ReadAsStringAsync(), PaidAt = DateTimeOffset.UtcNow };
    }

    public async Task Refund(RefundRequest request)
    {
        await _http.PostAsync($"refunds/{request.PaymentId}", null);
    }
}

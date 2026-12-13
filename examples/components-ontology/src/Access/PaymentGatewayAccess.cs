namespace HarbourEvents.Access;

public interface IPaymentGatewayAccess
{
    Task<string> Capture(long invoiceId, decimal amount);
    Task Refund(long paymentId, decimal amount);
}

// Not registered as a service: BillingManager's dependency resolves to its only implementer (inferred).
public class PaymentGatewayAccess : IPaymentGatewayAccess
{
    private readonly HttpClient _http;

    public PaymentGatewayAccess(IHttpClientFactory factory)
    {
        _http = factory.CreateClient("PaymentGateway");
    }

    public async Task<string> Capture(long invoiceId, decimal amount)
    {
        var response = await _http.PostAsync($"captures/{invoiceId}", null);
        return await response.Content.ReadAsStringAsync();
    }

    public async Task Refund(long paymentId, decimal amount)
    {
        await _http.PostAsync($"refunds/{paymentId}", null);
    }
}

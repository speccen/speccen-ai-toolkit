namespace Fixture.Access;

public interface IPaymentAccess
{
    Task Charge(decimal amount);
}

public class PaymentAccess : IPaymentAccess
{
    private readonly HttpClient _http;

    public PaymentAccess(IHttpClientFactory factory)
    {
        _http = factory.CreateClient("PaymentClient");
    }

    public async Task Charge(decimal amount)
    {
        await _http.PostAsync("charges", null);
    }
}

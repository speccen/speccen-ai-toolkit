namespace Fixture.Access;

public interface IPaymentAccess
{
    Task Charge(decimal amount);
    Fixture.Contracts.ReceiptDto Receipt();
    Fixture.Contracts.V2.ReceiptDto ReceiptV2();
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

    public Fixture.Contracts.ReceiptDto Receipt() => new();

    public Fixture.Contracts.V2.ReceiptDto ReceiptV2() => new();
}

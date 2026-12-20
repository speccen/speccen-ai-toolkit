using Shop.Contracts;
using Shop.Data;

namespace Shop.Access;

public interface IPaymentAccess
{
    Task Charge(long orderId, decimal amount);
}

public class PaymentAccess : IPaymentAccess
{
    private readonly HttpClient _http;

    public PaymentAccess(HttpClient http)
    {
        _http = http;
    }

    public Task Charge(long orderId, decimal amount) => _http.PostAsync("/charge", null);
}

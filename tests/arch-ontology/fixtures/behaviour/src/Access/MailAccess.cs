using Shop.Contracts;
using Shop.Data;

namespace Shop.Access;

public interface IMailAccess
{
    Task Send(long orderId);
}

public class MailAccess : IMailAccess
{
    private readonly HttpClient _http;

    public MailAccess(HttpClient http)
    {
        _http = http;
    }

    public Task Send(long orderId) => _http.PostAsync("/send", null);
}

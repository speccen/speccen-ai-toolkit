using Shop.Contracts;
using Shop.Data;

namespace Shop.Access;

public interface IVipDeskAccess
{
    Task Notify(long orderId);
}

public class VipDeskAccess : IVipDeskAccess
{
    private readonly HttpClient _http;

    public VipDeskAccess(HttpClient http)
    {
        _http = http;
    }

    public Task Notify(long orderId) => _http.PostAsync("/notify", null);
}

using Shop.Contracts;
using Shop.Data;

namespace Shop.Access;

public interface IAuditAccess
{
    Task Log(long orderId);
}

public class AuditAccess : IAuditAccess
{
    private readonly HttpClient _http;

    public AuditAccess(HttpClient http)
    {
        _http = http;
    }

    public Task Log(long orderId) => _http.PostAsync("/log", null);
}

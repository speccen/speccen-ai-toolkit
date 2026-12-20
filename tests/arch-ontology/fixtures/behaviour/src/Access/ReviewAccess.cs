using Shop.Contracts;
using Shop.Data;

namespace Shop.Access;

public interface IReviewAccess
{
    Task Flag(long orderId);
}

public class ReviewAccess : IReviewAccess
{
    private readonly HttpClient _http;

    public ReviewAccess(HttpClient http)
    {
        _http = http;
    }

    public Task Flag(long orderId) => _http.PostAsync("/flag", null);
}

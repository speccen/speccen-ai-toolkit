using Fixture.Contracts;

namespace Fixture.Engines;

public interface IShowcaseBase
{
    int Count();
}

public interface IShowcaseEngine : IShowcaseBase
{
    void Tag(params string[] tags);
    bool TryFind(int id, out Fixture.Contracts.BookingDto found);
    (int Low, int High) Range(ref int start, int step = 1, string? note = null);
    T First<T>(IReadOnlyList<T> items);
    Task Run(int id);
    Task Run(int id, CancellationToken token);
}

public class ShowcaseEngine : IShowcaseEngine, IDisposable
{
    public int Count() => 0;

    public void Tag(params string[] tags)
    {
    }

    public bool TryFind(int id, out BookingDto found)
    {
        found = null!;
        return false;
    }

    public (int Low, int High) Range(ref int start, int step = 1, string? note = null) => (start, start + step);

    public T First<T>(IReadOnlyList<T> items) => items[0];

    public Task Run(int id) => Task.CompletedTask;

    public Task Run(int id, CancellationToken token) => Task.CompletedTask;

    public void Helper()
    {
    }

    public void Dispose()
    {
    }
}

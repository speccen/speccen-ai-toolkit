namespace Fixture.Engines;

public class LooseEngine
{
    public decimal Round(decimal value, int digits = 2) => Math.Round(value, digits);
}

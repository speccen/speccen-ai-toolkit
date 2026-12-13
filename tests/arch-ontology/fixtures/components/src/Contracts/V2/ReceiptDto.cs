namespace Fixture.Contracts.V2;

/// <summary>The second version of the receipt: same short name, other namespace.</summary>
public class ReceiptDto
{
    public string Reference { get; set; } = "";
    public int Version { get; set; } = 2;
}

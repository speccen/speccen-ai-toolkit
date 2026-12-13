namespace HarbourEvents.Contracts;

/// <summary>One upcoming session, as listed on the public schedule.</summary>
public record SessionSummaryDto(long Id, string Title, DateTimeOffset StartsAt, string? Location);

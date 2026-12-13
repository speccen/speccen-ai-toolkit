using AutoMapper;

namespace Fixture.Mapping;

public class VenueProfile : Profile
{
    public VenueProfile()
    {
        CreateMap<Fixture.Data.Venue, Fixture.Contracts.VenueDto>().ReverseMap();
    }
}

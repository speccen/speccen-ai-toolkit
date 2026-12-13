using AutoMapper;
using HarbourEvents.Contracts;
using HarbourEvents.Data;

namespace HarbourEvents.Mapping;

public class HarbourProfile : Profile
{
    public HarbourProfile()
    {
        CreateMap<Booking, BookingDto>();
        CreateMap<Invoice, InvoiceDto>().ReverseMap();
    }
}

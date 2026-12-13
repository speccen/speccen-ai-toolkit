using Fixture.Access;
using Fixture.Data;
using Fixture.Engines;
using Fixture.Managers;

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddDbContext<AppDbContext>();
builder.Services.AddScoped<IBookingManager, BookingManager>();
builder.Services.AddScoped<IPricingEngine, PricingEngine>();
builder.Services.AddScoped<IVenueAccess, VenueAccess>();
builder.Services.AddScoped<IPaymentAccess, PaymentAccess>();
builder.Services.AddHttpClient("PaymentClient", client =>
{
    client.BaseAddress = new Uri("https://pay.example.com/api/");
});
// builder.Services.AddScoped<IAuditEngine, AuditEngine>();  -- not registered on purpose

var app = builder.Build();
app.Run();

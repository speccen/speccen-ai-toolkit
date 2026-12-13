using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Infrastructure;

namespace Fixture.Migrations
{
    [DbContext(typeof(Fixture.Data.AppDbContext))]
    partial class AppDbContextModelSnapshot : ModelSnapshot
    {
        protected override void BuildModel(ModelBuilder modelBuilder)
        {
            modelBuilder.Entity("Fixture.Data.Venue", b =>
                {
                    b.Property<int>("Id");
                    b.ToTable("venue", "venues");
                });
        }
    }
}

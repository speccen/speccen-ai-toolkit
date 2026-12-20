using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class AppDbContext : DbContext
{
    public DbSet<Order> Orders { get; set; }
    public DbSet<Customer> Customers { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Order>().ToTable("order", "sales");
        modelBuilder.Entity<Customer>().ToTable("customer", "sales");
    }
}

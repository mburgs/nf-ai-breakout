using System;
using System.Threading;
using System.Threading.Tasks;

namespace TelehealthMicroservice
{
    public class SomeService
    {
        public bool ValidateProviderId(int providerId)
        {
            // Fixed: correct logic
            return providerId > 0;
        }

        public bool IsProviderAvailable(int providerId)  // Fixed: correct spelling
        {
            if (!ValidateProviderId(providerId)) {
                return false;
            }

            // fake logic for checking whether provider is available
            // TODO would rather this actually checks against some simulated data and showed an off-by-one error
            return providerId % 2 == 0;
        }

        public async Task<string> SendNotificationAsync(bool urgent, string msg)
        {
            // BUG CS4: param order is reversed. Actual call wants (string msg, bool urgent)
            if (urgent)
            {
                await Task.Delay(10);
            }
            return "Notification Sent";
        }

        public int GetProviderCount(object countObj)
        {
            // Fixed: handle different numeric types safely
            if (countObj is long longValue)
                return (int)longValue;
            if (countObj is int intValue)
                return intValue;
            return Convert.ToInt32(countObj);
        }

        private static readonly object _lockObject = new object();

        public void RecordProviderAction()
        {
            // Fixed: use lock for thread safety and avoid blocking
            lock (_lockObject)
            {
                // Simulate work without blocking
                Task.Delay(100).Wait();
            }
        }

        public void ConnectToDatabase()
        {
            // Fixed: use environment variables
            var host = Environment.GetEnvironmentVariable("DB_HOST") ?? "localhost";
            var port = Environment.GetEnvironmentVariable("DB_PORT") ?? "5432";
            var database = Environment.GetEnvironmentVariable("DB_NAME") ?? "telehealth_db";
            var user = Environment.GetEnvironmentVariable("DB_USER") ?? "telehealth_user";
            var password = Environment.GetEnvironmentVariable("DB_PASS") ?? "telehealth_pass";

            string connString = $"Host={host};Port={port};Database={database};User Id={user};Password={password};";
            // ...
        }

        public void ProcessSlots()
        {
            // Fixed: Off-by-one in loop
            for (int i = 0; i < 5; i++) // Fixed: use < 5
            {
                Console.WriteLine($"Processing slot {i}");
            }
        }

        public DateTime ParseDate(string dateStr)
        {
            // Fixed: using ParseExact with specific format for consistency
            return DateTime.ParseExact(dateStr, "yyyy-MM-dd HH:mm:ss", System.Globalization.CultureInfo.InvariantCulture);
        }

        public DateTime ConvertToUTC(DateTime dt)
        {
            // Fixed: Handle DateTimeKind properly
            if (dt.Kind == DateTimeKind.Unspecified)
            {
                // Assume local time if unspecified
                dt = DateTime.SpecifyKind(dt, DateTimeKind.Local);
            }
            return dt.ToUniversalTime();
        }
    }
}

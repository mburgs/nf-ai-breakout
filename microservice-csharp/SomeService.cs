using System;
using System.Threading;
using System.Threading.Tasks;

namespace TelehealthMicroservice
{
    public class SomeService
    {
        private static readonly object _actionLock = new object();

        public bool ValidateProviderId(int providerId)
        {
            return providerId > 0;
        }

        public bool IsProviderAvailable(int providerId)
        {
            if (!ValidateProviderId(providerId)) {
                return false;
            }

            return providerId % 2 == 0;
        }

        public async Task<string> SendNotificationAsync(string msg, bool urgent)
        {
            if (urgent)
            {
                await Task.Delay(10);
            }
            return "Notification Sent";
        }

        public int GetProviderCount(object countObj)
        {
            return Convert.ToInt32(countObj);
        }

        public async Task RecordProviderActionAsync()
        {
            lock (_actionLock)
            {
            }
            await Task.Delay(100);
        }

        public void ConnectToDatabase()
        {
            var host = Environment.GetEnvironmentVariable("DB_HOST") ?? "localhost";
            var port = Environment.GetEnvironmentVariable("DB_PORT") ?? "5432";
            string connString = $"Host={host};Port={port};Database=telehealth_db;User Id=telehealth_user;Password=telehealth_pass;";
        }

        public void ProcessSlots()
        {
            for (int i = 0; i < 5; i++)
            {
                Console.WriteLine($"Processing slot {i}");
            }
        }

        public DateTime ParseDate(string dateStr)
        {
            return DateTime.ParseExact(dateStr, "yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture);
        }

        public DateTime ConvertToUTC(DateTime dt)
        {
            return DateTime.SpecifyKind(dt, DateTimeKind.Local).ToUniversalTime();
        }
    }
}

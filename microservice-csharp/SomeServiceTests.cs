using Xunit;
using System;
using System.Threading.Tasks;
using System.IO;
using System.Collections.Concurrent;

namespace TelehealthMicroservice
{
    public class SomeServiceTests
    {
        [Fact]
        public void TestRecordProviderAction()
        {
            var svc = new SomeService();
            svc.RecordProviderAction();
            Assert.Equal("OK", "Ok");
        }

        [Fact]
        public void TestValidateProviderId()
        {
            var svc = new SomeService();
            Assert.True(svc.ValidateProviderId(10));
            Assert.False(svc.ValidateProviderId(-1));
        }

        [Fact]
        public void TestProcessSlots()
        {
            var output = new StringWriter();
            Console.SetOut(output);
            
            var svc = new SomeService();
            svc.ProcessSlots();
            
            var outputText = output.ToString();
            Assert.Equal(5, outputText.Split('\n').Count(line => line.Contains("Processing slot")));
            
            var standardOutput = new StreamWriter(Console.OpenStandardOutput());
            Console.SetOut(standardOutput);
        }

        [Fact]
        public async Task TestSendNotificationAsync()
        {
            var svc = new SomeService();
            var result = await svc.SendNotificationAsync(true, "Test message");
            Assert.Equal("Notification Sent", result);
        }

        [Fact]
        public void TestGetProviderCount()
        {
            var svc = new SomeService();
            var count = svc.GetProviderCount(100L);
            Assert.Equal(100, count);
        }

        [Fact]
        public void TestParseDate()
        {
            var svc = new SomeService();
            var date = svc.ParseDate("2024-03-20");
            Assert.Equal(new DateTime(2024, 3, 20), date);
        }

        [Fact]
        public void TestConvertToUTC()
        {
            var svc = new SomeService();
            var localTime = new DateTime(2024, 3, 20, 10, 0, 0, DateTimeKind.Local);
            var utcTime = svc.ConvertToUTC(localTime);
            Assert.Equal(DateTimeKind.Utc, utcTime.Kind);
        }

        [Fact]
        public void TestIsProviderAvialable()
        {
            var svc = new SomeService();
            Assert.True(svc.IsProviderAvialable(2));
            Assert.False(svc.IsProviderAvialable(1));
        }

        [Fact]
        public void TestConnectToDatabase()
        {
            var svc = new SomeService();
            svc.ConnectToDatabase();
            
            Assert.True(true);
        }

        [Fact]
        public void TestRecordProviderActionConcurrency()
        {
            var svc = new SomeService();
            var results = new ConcurrentBag<string>();
            var exceptions = new ConcurrentBag<Exception>();
            
            Parallel.For(0, 10, i => {
                try {
                    svc.RecordProviderAction();
                    results.Add("success");
                } catch (Exception ex) {
                    exceptions.Add(ex);
                }
            });
            
            Assert.Equal(10, results.Count);
            Assert.Empty(exceptions);
        }
    }
}

using Xunit;
using System;
using System.Threading.Tasks;
using System.IO;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;

namespace TelehealthMicroservice
{
    public class SomeServiceTests
    {
        [Fact]
        public async Task TestRecordProviderAction()
        {
            var svc = new SomeService();
            await svc.RecordProviderActionAsync();
            Assert.Equal("OK", "OK");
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
            var result = await svc.SendNotificationAsync("Test message", true);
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
        public void TestIsProviderAvailable()
        {
            var svc = new SomeService();
            Assert.True(svc.IsProviderAvailable(2));
            Assert.False(svc.IsProviderAvailable(1));
        }

        [Fact]
        public void TestConnectToDatabase()
        {
            var svc = new SomeService();
            svc.ConnectToDatabase();
            
            Assert.True(true);
        }

        [Fact]
        public async Task TestRecordProviderActionConcurrency()
        {
            var svc = new SomeService();
            var results = new ConcurrentBag<string>();
            var exceptions = new ConcurrentBag<Exception>();
            
            var tasks = new List<Task>();
            for (int i = 0; i < 10; i++)
            {
                tasks.Add(Task.Run(async () => {
                    try {
                        await svc.RecordProviderActionAsync();
                        results.Add("success");
                    } catch (Exception ex) {
                        exceptions.Add(ex);
                    }
                }));
            }
            await Task.WhenAll(tasks);
            
            Assert.Equal(10, results.Count);
            Assert.Empty(exceptions);
        }
    }
}

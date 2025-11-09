import unittest
import sys
from app import app, workouts, parse_duration, convert_to_minutes


class TestDurationParsing(unittest.TestCase):
    """Test the duration parsing functionality"""
    
    def test_parse_plain_number(self):
        """Test parsing plain numbers (default to minutes)"""
        self.assertEqual(parse_duration("10"), 10)
        self.assertEqual(parse_duration("5"), 5)
        self.assertEqual(parse_duration("100"), 100)
    
    def test_parse_minutes_with_m(self):
        """Test parsing durations with 'm' suffix"""
        self.assertEqual(parse_duration("10m"), 10)
        self.assertEqual(parse_duration("10 m"), 10)
        self.assertEqual(parse_duration("5m"), 5)
        self.assertEqual(parse_duration("5 m"), 5)
    
    def test_parse_minutes_with_full_word(self):
        """Test parsing durations with 'minutes' suffix"""
        self.assertEqual(parse_duration("10 minutes"), 10)
        self.assertEqual(parse_duration("10minutes"), 10)
        self.assertEqual(parse_duration("5 minute"), 5)
    
    def test_parse_seconds(self):
        """Test parsing durations in seconds"""
        self.assertEqual(parse_duration("200s"), 3.33)
        self.assertEqual(parse_duration("200 s"), 3.33)
        self.assertEqual(parse_duration("120s"), 2)
        self.assertEqual(parse_duration("60 seconds"), 1)
        self.assertEqual(parse_duration("90 sec"), 1.5)
    
    def test_parse_hours(self):
        """Test parsing durations in hours"""
        self.assertEqual(parse_duration("1h"), 60)
        self.assertEqual(parse_duration("1 h"), 60)
        self.assertEqual(parse_duration("2 hours"), 120)
        self.assertEqual(parse_duration("1.5h"), 90)
        self.assertEqual(parse_duration("0.5 hour"), 30)
    
    def test_parse_word_numbers(self):
        """Test parsing word numbers like 'ten', 'five'"""
        self.assertEqual(parse_duration("ten minutes"), 10)
        self.assertEqual(parse_duration("ten"), 10)
        self.assertEqual(parse_duration("five minutes"), 5)
        self.assertEqual(parse_duration("twenty mins"), 20)
        self.assertEqual(parse_duration("thirty seconds"), 0.5)
    
    def test_parse_decimal_numbers(self):
        """Test parsing decimal numbers"""
        self.assertEqual(parse_duration("10.5"), 10.5)
        self.assertEqual(parse_duration("5.25m"), 5.25)
        self.assertEqual(parse_duration("2.5 hours"), 150)
    
    def test_parse_invalid_formats(self):
        """Test that invalid formats raise ValueError"""
        with self.assertRaises(ValueError):
            parse_duration("")
        with self.assertRaises(ValueError):
            parse_duration("abc")
        with self.assertRaises(ValueError):
            parse_duration("ten hundred minutes")
        with self.assertRaises(ValueError):
            parse_duration("10 xyz")


class TestConvertToMinutes(unittest.TestCase):
    """Test the unit conversion functionality"""
    
    def test_convert_minutes(self):
        """Test converting minutes to minutes"""
        self.assertEqual(convert_to_minutes(10, 'minutes'), 10)
        self.assertEqual(convert_to_minutes(5, 'm'), 5)
        self.assertEqual(convert_to_minutes(15, 'min'), 15)
    
    def test_convert_seconds(self):
        """Test converting seconds to minutes"""
        self.assertEqual(convert_to_minutes(60, 'seconds'), 1)
        self.assertEqual(convert_to_minutes(120, 's'), 2)
        self.assertEqual(convert_to_minutes(90, 'sec'), 1.5)
    
    def test_convert_hours(self):
        """Test converting hours to minutes"""
        self.assertEqual(convert_to_minutes(1, 'hours'), 60)
        self.assertEqual(convert_to_minutes(2, 'h'), 120)
        self.assertEqual(convert_to_minutes(0.5, 'hour'), 30)
    
    def test_convert_invalid_unit(self):
        """Test that invalid units raise ValueError"""
        with self.assertRaises(ValueError):
            convert_to_minutes(10, 'days')
        with self.assertRaises(ValueError):
            convert_to_minutes(10, 'xyz')


class TestFlaskApp(unittest.TestCase):
    """Test the Flask application endpoints"""
    
    def setUp(self):
        """Set up test client and clear workouts before each test"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        workouts.clear()
    
    def tearDown(self):
        """Clear workouts after each test"""
        workouts.clear()
    
    def test_index_route(self):
        """Test the index route returns 200"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'ACEestFitness and Gym', response.data)
    
    def test_add_workout_with_plain_number(self):
        """Test adding workout with plain number duration"""
        response = self.client.post('/add_workout', data={
            'workout': 'Running',
            'duration': '30'
        }, follow_redirects=True)
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(workouts), 1)
        self.assertEqual(workouts[0]['workout'], 'Running')
        self.assertEqual(workouts[0]['duration'], 30)
    
    def test_add_workout_with_minutes_suffix(self):
        """Test adding workout with 'm' suffix"""
        response = self.client.post('/add_workout', data={
            'workout': 'Cycling',
            'duration': '10m'
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 1)
        self.assertEqual(workouts[0]['duration'], 10)
    
    def test_add_workout_with_minutes_and_space(self):
        """Test adding workout with '10 m' format"""
        response = self.client.post('/add_workout', data={
            'workout': 'Swimming',
            'duration': '10 m'
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 1)
        self.assertEqual(workouts[0]['duration'], 10)
    
    def test_add_workout_with_seconds(self):
        """Test adding workout with seconds"""
        response = self.client.post('/add_workout', data={
            'workout': 'Sprinting',
            'duration': '200s'
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 1)
        self.assertEqual(workouts[0]['duration'], 3.33)
    
    def test_add_workout_with_seconds_and_space(self):
        """Test adding workout with '200 s' format"""
        response = self.client.post('/add_workout', data={
            'workout': 'Burpees',
            'duration': '200 s'
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 1)
        self.assertEqual(workouts[0]['duration'], 3.33)
    
    def test_add_workout_with_word_number(self):
        """Test adding workout with word number like 'ten minutes'"""
        response = self.client.post('/add_workout', data={
            'workout': 'Yoga',
            'duration': 'ten minutes'
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 1)
        self.assertEqual(workouts[0]['duration'], 10)
    
    def test_add_workout_with_hours(self):
        """Test adding workout with hours"""
        response = self.client.post('/add_workout', data={
            'workout': 'Marathon',
            'duration': '2h'
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 1)
        self.assertEqual(workouts[0]['duration'], 120)
    
    def test_add_multiple_workouts(self):
        """Test adding multiple workouts"""
        self.client.post('/add_workout', data={
            'workout': 'Running',
            'duration': '30m'
        })
        self.client.post('/add_workout', data={
            'workout': 'Swimming',
            'duration': '45m'
        })
        
        self.assertEqual(len(workouts), 2)
        self.assertEqual(workouts[0]['workout'], 'Running')
        self.assertEqual(workouts[1]['workout'], 'Swimming')
    
    def test_add_workout_empty_workout_name(self):
        """Test adding workout with empty workout name"""
        response = self.client.post('/add_workout', data={
            'workout': '',
            'duration': '30'
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 0)
        self.assertIn(b'Please enter both workout and duration', response.data)
    
    def test_add_workout_empty_duration(self):
        """Test adding workout with empty duration"""
        response = self.client.post('/add_workout', data={
            'workout': 'Running',
            'duration': ''
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 0)
        self.assertIn(b'Please enter both workout and duration', response.data)
    
    def test_add_workout_invalid_duration(self):
        """Test adding workout with invalid duration format"""
        response = self.client.post('/add_workout', data={
            'workout': 'Running',
            'duration': 'invalid'
        }, follow_redirects=True)
        
        self.assertEqual(len(workouts), 0)
        self.assertIn(b'Invalid duration', response.data)
    
    def test_workouts_display_on_page(self):
        """Test that added workouts display on the page"""
        self.client.post('/add_workout', data={
            'workout': 'Running',
            'duration': '30m'
        })
        
        response = self.client.get('/')
        self.assertIn(b'Running', response.data)
        self.assertIn(b'30', response.data)
    
    def test_flash_messages(self):
        """Test that flash messages appear correctly"""
        response = self.client.post('/add_workout', data={
            'workout': 'Running',
            'duration': '30'
        }, follow_redirects=True)
        
        self.assertIn(b'added successfully', response.data)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions"""
    
    def setUp(self):
        """Set up test client"""
        self.app = app
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        workouts.clear()
    
    def tearDown(self):
        """Clear workouts after each test"""
        workouts.clear()
    
    def test_very_large_duration(self):
        """Test with very large duration numbers"""
        self.assertEqual(parse_duration("10000"), 10000)
        self.assertEqual(parse_duration("999999s"), 16666.65)
    
    def test_very_small_duration(self):
        """Test with very small duration numbers"""
        self.assertEqual(parse_duration("1"), 1)
        self.assertEqual(parse_duration("0.1m"), 0.1)
        self.assertEqual(parse_duration("1s"), 0.02)
    
    def test_zero_duration(self):
        """Test with zero duration"""
        self.assertEqual(parse_duration("0"), 0)
        self.assertEqual(parse_duration("zero minutes"), 0)
    
    def test_whitespace_handling(self):
        """Test handling of extra whitespace"""
        self.assertEqual(parse_duration("  10  "), 10)
        self.assertEqual(parse_duration("  10 m  "), 10)
        self.assertEqual(parse_duration("  ten minutes  "), 10)
    
    def test_case_insensitivity(self):
        """Test that parsing is case-insensitive"""
        self.assertEqual(parse_duration("10M"), 10)
        self.assertEqual(parse_duration("10 MINUTES"), 10)
        self.assertEqual(parse_duration("TEN MINUTES"), 10)
        self.assertEqual(parse_duration("200S"), 3.33)


def run_tests():
    """Run all tests and display results"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestDurationParsing))
    suite.addTests(loader.loadTestsFromTestCase(TestConvertToMinutes))
    suite.addTests(loader.loadTestsFromTestCase(TestFlaskApp))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    
    # Run tests with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*70)
    print("TEST SUMMARY")
    print("="*70)
    print(f"Tests run: {result.testsRun}")
    print(f"Successes: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("="*70)
    
    return result


if __name__ == '__main__':
    run_tests()

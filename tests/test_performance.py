"""
Performance tests for the Timetable Optimizer system.
Tests system behavior with large datasets and many combinations.
"""

import pytest
import time
from timetable_optimizer.optimizer import TimetableOptimizer
from timetable_optimizer.models.preferences import ScoringPreferences
from tests.test_data.sample_timetables import LARGE_TIMETABLE


class TestPerformance:
    """Performance tests for large dataset scenarios."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.optimizer = TimetableOptimizer()
    
    def test_large_combination_performance(self):
        """Test performance with large number of combinations."""
        # LARGE_TIMETABLE has 6 subjects with 3 sections each = 3^6 = 729 combinations
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101', 'ENG101', 'HIST101']
        
        start_time = time.time()
        
        result = self.optimizer.optimize_timetable(
            LARGE_TIMETABLE,
            selected_subjects,
            top_n=10
        )
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should complete within reasonable time (adjust threshold as needed)
        assert execution_time < 5.0, f"Execution took {execution_time:.2f} seconds, expected < 5.0"
        
        # Verify results
        expected_combinations = 3 ** 5  # 3 sections per subject, 5 subjects
        assert result.total_combinations == expected_combinations
        assert len(result.valid_timetables) > 0
        assert len(result.top_recommendations) <= 10
        
        print(f"Large combination test: {execution_time:.3f}s for {expected_combinations} combinations")
    
    def test_parsing_performance_large_text(self):
        """Test parsing performance with large timetable text."""
        # Create very large timetable text by repeating LARGE_TIMETABLE
        large_text = "\n".join([LARGE_TIMETABLE] * 10)  # 10x larger
        
        start_time = time.time()
        
        available_subjects = self.optimizer.get_available_subjects(large_text)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should parse quickly
        assert execution_time < 2.0, f"Parsing took {execution_time:.2f} seconds, expected < 2.0"
        
        # Verify parsing results
        assert len(available_subjects) > 0
        
        print(f"Large text parsing: {execution_time:.3f}s for {len(large_text.split())} lines")
    
    def test_constraint_solving_performance(self):
        """Test constraint solving performance with many conflicts."""
        # Create timetable with many potential conflicts
        conflicting_text = self._generate_conflicting_timetable(subjects=8, sections_per_subject=4)
        
        selected_subjects = [f'SUBJ{i:03d}' for i in range(1, 6)]  # Select 5 subjects
        
        start_time = time.time()
        
        result = self.optimizer.optimize_timetable(
            conflicting_text,
            selected_subjects,
            top_n=5
        )
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should handle conflicts efficiently
        assert execution_time < 3.0, f"Constraint solving took {execution_time:.2f} seconds, expected < 3.0"
        
        # Verify some combinations were processed
        assert result.total_combinations > 0
        
        print(f"Constraint solving: {execution_time:.3f}s for {result.total_combinations} combinations")
    
    def test_scoring_performance(self):
        """Test scoring performance with many valid timetables."""
        # Create timetable with no conflicts but many combinations
        non_conflicting_text = self._generate_non_conflicting_timetable(subjects=6, sections_per_subject=3)
        
        selected_subjects = [f'SUBJ{i:03d}' for i in range(1, 5)]  # Select 4 subjects
        
        start_time = time.time()
        
        result = self.optimizer.optimize_timetable(
            non_conflicting_text,
            selected_subjects,
            top_n=20
        )
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Should score efficiently
        assert execution_time < 2.0, f"Scoring took {execution_time:.2f} seconds, expected < 2.0"
        
        # All combinations should be valid (no conflicts)
        assert result.invalid_combinations == 0
        assert len(result.valid_timetables) == result.total_combinations
        
        print(f"Scoring performance: {execution_time:.3f}s for {len(result.valid_timetables)} timetables")
    
    def test_memory_usage_large_dataset(self):
        """Test memory usage with large datasets."""
        try:
            import psutil
            import os
        except ImportError:
            pytest.skip("psutil not available for memory testing")
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Process large dataset
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101', 'ENG101']
        
        result = self.optimizer.optimize_timetable(
            LARGE_TIMETABLE,
            selected_subjects,
            top_n=50
        )
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (adjust threshold as needed)
        assert memory_increase < 100, f"Memory increased by {memory_increase:.1f}MB, expected < 100MB"
        
        # Verify results were generated
        assert len(result.valid_timetables) > 0
        
        print(f"Memory usage: {memory_increase:.1f}MB increase for {result.total_combinations} combinations")
    
    def test_scalability_increasing_subjects(self):
        """Test scalability as number of subjects increases."""
        base_text = self._generate_non_conflicting_timetable(subjects=10, sections_per_subject=2)
        
        execution_times = []
        combination_counts = []
        
        # Test with increasing number of subjects
        for num_subjects in range(2, 7):  # 2 to 6 subjects
            selected_subjects = [f'SUBJ{i:03d}' for i in range(1, num_subjects + 1)]
            
            start_time = time.time()
            
            result = self.optimizer.optimize_timetable(
                base_text,
                selected_subjects,
                top_n=5
            )
            
            end_time = time.time()
            execution_time = end_time - start_time
            
            execution_times.append(execution_time)
            combination_counts.append(result.total_combinations)
            
            # Each test should complete within reasonable time
            assert execution_time < 10.0, f"{num_subjects} subjects took {execution_time:.2f}s, expected < 10.0"
        
        # Print scalability results
        for i, (subjects, time_taken, combinations) in enumerate(zip(range(2, 7), execution_times, combination_counts)):
            print(f"{subjects} subjects: {time_taken:.3f}s for {combinations} combinations")
        
        # Verify exponential growth is handled reasonably
        assert all(t < 10.0 for t in execution_times), "Some tests exceeded time limit"
    
    def test_custom_preferences_performance(self):
        """Test performance impact of custom preferences."""
        custom_preferences = ScoringPreferences(
            base_score=150,
            early_morning_penalty=30,
            three_day_bonus=75,
            four_day_bonus=30,
            gap_penalty_per_hour=8,
            late_evening_penalty=15
        )
        
        optimizer = TimetableOptimizer(custom_preferences)
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101', 'ENG101']
        
        start_time = time.time()
        
        result = optimizer.optimize_timetable(
            LARGE_TIMETABLE,
            selected_subjects,
            top_n=10
        )
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Custom preferences shouldn't significantly impact performance
        assert execution_time < 3.0, f"Custom preferences took {execution_time:.2f}s, expected < 3.0"
        
        # Verify results
        assert len(result.valid_timetables) > 0
        assert all(t.score is not None for t in result.valid_timetables)
        
        print(f"Custom preferences: {execution_time:.3f}s for {result.total_combinations} combinations")
    
    def test_top_n_performance_impact(self):
        """Test performance impact of different top_n values."""
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        execution_times = []
        top_n_values = [1, 5, 10, 20, 50]
        
        for top_n in top_n_values:
            start_time = time.time()
            
            result = self.optimizer.optimize_timetable(
                LARGE_TIMETABLE,
                selected_subjects,
                top_n=top_n
            )
            
            end_time = time.time()
            execution_time = end_time - start_time
            execution_times.append(execution_time)
            
            # Verify correct number of recommendations
            assert len(result.top_recommendations) <= top_n
            
            print(f"top_n={top_n}: {execution_time:.3f}s, {len(result.top_recommendations)} recommendations")
        
        # top_n shouldn't significantly impact performance (it's just slicing)
        max_time = max(execution_times)
        min_time = min(execution_times)
        time_variance = max_time - min_time
        
        assert time_variance < 1.0, f"top_n variance {time_variance:.2f}s too high, expected < 1.0s"
    
    def test_concurrent_optimization_simulation(self):
        """Test behavior under simulated concurrent usage."""
        import threading
        import queue
        
        results_queue = queue.Queue()
        selected_subjects = ['MATH101', 'PHYS101', 'CHEM101']
        
        def optimize_worker(worker_id):
            """Worker function for concurrent optimization."""
            try:
                optimizer = TimetableOptimizer()  # Each thread gets its own optimizer
                start_time = time.time()
                
                result = optimizer.optimize_timetable(
                    LARGE_TIMETABLE,
                    selected_subjects,
                    top_n=5
                )
                
                end_time = time.time()
                execution_time = end_time - start_time
                
                results_queue.put((worker_id, execution_time, len(result.valid_timetables)))
            except Exception as e:
                results_queue.put((worker_id, None, str(e)))
        
        # Start multiple threads
        threads = []
        num_threads = 3
        
        start_time = time.time()
        
        for i in range(num_threads):
            thread = threading.Thread(target=optimize_worker, args=(i,))
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        total_time = time.time() - start_time
        
        # Collect results
        results = []
        while not results_queue.empty():
            results.append(results_queue.get())
        
        # Verify all threads completed successfully
        assert len(results) == num_threads
        
        for worker_id, execution_time, valid_count in results:
            assert execution_time is not None, f"Worker {worker_id} failed"
            assert isinstance(valid_count, int), f"Worker {worker_id} returned invalid result"
            assert valid_count > 0, f"Worker {worker_id} found no valid timetables"
        
        print(f"Concurrent test: {total_time:.3f}s total for {num_threads} threads")
        for worker_id, execution_time, valid_count in results:
            print(f"  Worker {worker_id}: {execution_time:.3f}s, {valid_count} valid timetables")
    
    def _generate_conflicting_timetable(self, subjects: int, sections_per_subject: int) -> str:
        """Generate timetable text with many potential conflicts."""
        lines = []
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        
        for subj_num in range(1, subjects + 1):
            subject_code = f'SUBJ{subj_num:03d}'
            subject_name = f'Subject{subj_num}'
            
            for sect_num in range(1, sections_per_subject + 1):
                section = f'SEC{sect_num}'
                
                # Create overlapping times to test conflict detection
                day = days[(subj_num + sect_num) % len(days)]
                start_hour = 10 + (sect_num % 3)  # 10, 11, 12
                end_hour = start_hour + 2
                
                time_slot = f'{start_hour:02d}:00-{end_hour:02d}:00'
                venue = f'Room{subj_num}{sect_num}'
                
                lines.append(f'{subject_code} {subject_name} {section} {day} {time_slot} {venue}')
        
        return '\n'.join(lines)
    
    def _generate_non_conflicting_timetable(self, subjects: int, sections_per_subject: int) -> str:
        """Generate timetable text with no conflicts."""
        lines = []
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']
        
        time_slot_counter = 0
        
        for subj_num in range(1, subjects + 1):
            subject_code = f'SUBJ{subj_num:03d}'
            subject_name = f'Subject{subj_num}'
            
            for sect_num in range(1, sections_per_subject + 1):
                section = f'SEC{sect_num}'
                
                # Assign unique time slots to avoid conflicts
                day = days[time_slot_counter % len(days)]
                hour_offset = (time_slot_counter // len(days)) * 2
                start_hour = 8 + hour_offset
                end_hour = start_hour + 2
                
                time_slot = f'{start_hour:02d}:00-{end_hour:02d}:00'
                venue = f'Room{subj_num}{sect_num}'
                
                lines.append(f'{subject_code} {subject_name} {section} {day} {time_slot} {venue}')
                time_slot_counter += 1
        
        return '\n'.join(lines)
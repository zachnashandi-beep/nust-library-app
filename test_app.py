"""
Test script for the NUST Library Reservation Management System
Tests the linked list implementation without GUI
"""

from main import Queue, Node

def test_linked_list_implementation():
    """Test the linked list queue implementation"""
    print("🧪 Testing Linked List Queue Implementation")
    print("=" * 50)
    
    # Create a new queue
    queue = Queue()
    
    # Test 1: Create empty queue
    print("\n1. Creating empty queue...")
    queue.create_queue()
    print(f"   Queue is empty: {queue.is_empty()}")
    print(f"   Queue size: {queue.size}")
    
    # Test 2: Add reservations
    print("\n2. Adding reservations...")
    queue.enqueue("ST001", "Data Structures and Algorithms")
    queue.enqueue("ST002", "Introduction to Python")
    queue.enqueue("ST003", "Database Systems")
    queue.enqueue("ST004", "Computer Networks")
    
    print(f"   Queue size after adding: {queue.size}")
    print(f"   Queue is empty: {queue.is_empty()}")
    
    # Test 3: Display queue
    print("\n3. Displaying queue:")
    print(queue.display())
    
    # Test 4: Remove reservations
    print("\n4. Removing reservations...")
    removed1 = queue.dequeue()
    print(f"   Removed: {removed1}")
    print(f"   Queue size after removal: {queue.size}")
    
    removed2 = queue.dequeue()
    print(f"   Removed: {removed2}")
    print(f"   Queue size after removal: {queue.size}")
    
    # Test 5: Display updated queue
    print("\n5. Updated queue after removals:")
    print(queue.display())
    
    # Test 6: Remove all remaining
    print("\n6. Removing all remaining reservations...")
    while not queue.is_empty():
        removed = queue.dequeue()
        print(f"   Removed: {removed}")
    
    print(f"   Final queue size: {queue.size}")
    print(f"   Queue is empty: {queue.is_empty()}")
    
    # Test 7: Try to remove from empty queue
    print("\n7. Testing removal from empty queue...")
    removed = queue.dequeue()
    print(f"   Removed from empty queue: {removed}")
    
    # Test 8: Display empty queue
    print("\n8. Displaying empty queue:")
    print(queue.display())
    
    print("\n✅ All tests completed successfully!")

def test_node_class():
    """Test the Node class"""
    print("\n🧪 Testing Node Class")
    print("=" * 30)
    
    # Create a node
    node1 = Node("ST001", "Test Book")
    print(f"Node 1 - Student: {node1.student_number}, Book: {node1.book_title}")
    print(f"Node 1 next: {node1.next}")
    
    # Create another node and link them
    node2 = Node("ST002", "Another Book")
    node1.next = node2
    print(f"Node 1 next after linking: {node1.next}")
    print(f"Node 2 - Student: {node2.student_number}, Book: {node2.book_title}")
    
    print("✅ Node class test completed!")

if __name__ == "__main__":
    test_node_class()
    test_linked_list_implementation()

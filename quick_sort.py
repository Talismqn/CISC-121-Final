# look it's the thing i'm being graded on! here it is! woah! i am so happy about this information.
# this quick sort is slightly different because it's designed to sort a list of tuples based on their second values.
# see end of this file for an example.

def partition(A, low, high):
    # does sorting stuff and returns the index of the next pivot
    pivot = A[high][1]  # sets the pivot to the last element in the list. good a pick as any
    i = low - 1
    for j in range(low, high):
        if A[j][1] <= pivot:
            i += 1
            A[i], A[j] = A[j], A[i]
    A[i + 1], A[high] = A[high], A[i + 1]
    return i + 1

def quick_sort(A, low=0, high=None):
    if high is None:  # because i can't set high=len(A)-1 in the function for some silly reason :[
        high = len(A) - 1

    # base case
    if low >= high:
        return

    # recursive step
    p = partition(A, low, high)
    quick_sort(A, low, p - 1)
    quick_sort(A, p + 1, high)

# example. (i'm lowkey proud of myself for figuring out how to do the tuple thing)
example_list = [(0, 300), (1, 350), (2, 100)]
quick_sort(example_list)
print(example_list)

# Documentation 

## Description of Data Structures and algorithmic choices 
1. It's safer to use setatt() function to read hyper-parameters and it's compatible with @property and respect property setters where we validate our hyperparameters. 
2. To initialize rolling window buffer, we use numpy zeros instead of numpy empty since it's safer and doesn't contain random values. 
3. To update rolling window price_w, we use circular Queue algorithm to implement FIFO queque data structure. This algorithm have O(1) time complexity by using index tracking and preallocation. Instead, if we create an numpy array for each tick, or shift a numpy array for each tick, the time complexity will be O(n). 
4. We also use a sortedList data structure to track median calculation of price\_w on the fly. This also reduce the time complexity of median calculation from O(n) to O(1). 

## Big-O per call to update() 
1. enqueue: O(1) + O(log(n)), where O(log(n)) is for sortedList insert and remove. 
2. dequeue: O(1)
3. get(): O(n) since a new numpy array is allocated and the values are copied. 
4. median: O(1) calculating median from sortedList
5. abs\_dev\_w: O(n), vectorized array addition and absolute value calculation. 
6. MAD_w: O(n), median calculation for a unsorted array. 
7. ROBUST\_Z\_t: O(1) 

## Profiler run 
### The First Pass Solution
First, we run my first pass solution just try to analyze which will be the most time comsuming operation in our baseline solution. Our baseline solution use list to implement a FIFO queue for the rolling window operation and convert it to a numpy array before caculating the robust z score. It seems the algorithm we used to update the rolling price (prices\_w) array is very expensive.
This is because creating a new numpy array from a list has O(n) time complexity since numpy will copy each element of a list into a contiguous block of memory (O(n)). 

![First Pass Profile](/Users/yumu/src/tick_guard/perf1.png)

Notice that here we only test with 1 million data points since 10 million ticks will take too long to compute. 

### Second Solution 
A better idea is to use circular Queue to implement FIFO queue and rolling window calculation, which has time complexity O(1) for both enqueue and dequeue. The profiling results are: 

![Second Solution](/Users/yumu/src/tick_guard/perf2.png)

We can see that our solution is much faster than before and it almost doesn't cost much time to update price vector price_w. However, it seems the median calculation is still expensive. 

### Third Solution 
We can speed up median calculation using sortedList data structure, and since the insertion and remove all have time complexity of O(logn), updating rolling median using sortedList will only have O(logn) time complexity. The original offline median calculation has O(n) time complexity since we don't have sorted data. Let's look at the profiler results: 

![Third Solution](/Users/yumu/src/tick_guard/perf3.png)

We can see that the time spent will be reduced by half after we improve our median calculation for the price_w array. However, it might be impossible to speed up the median calculation for MAD\_w since median\_w changes for each tick and the past value for abs\_dev\_w cannot be used for future calculation. 

We can also run profiler for 10 million ticks: 

![Fourth Solution](/Users/yumu/src/tick_guard/perf4.png)




## Alternative Designs 
I started with a list to track rolling window price array and then convert this list to numpy array for each tick. It's very slow. Since pop(0) for a list has time complexity O(n) and construct a numpy array also has time complexity O(n). 

## AI Tools 
I asked ChatGPT about how to speed up rolling window array update and I learned the circular queue algorithm. I implemented this algorithm myself after learning the basic idea. The class I wrote is a simplified version that customized for this specific application. 




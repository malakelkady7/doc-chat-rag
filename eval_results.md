```

=== SUMMARY: original questions (20) ===
chunk/overlap  chunks    R@1    R@3    R@5    MRR   avg pages in top3
100/20            193    90%    95%    95%   0.92                 2.2
150/30            128    95%   100%   100%   0.97                 2.9
200/40             98    85%    90%    95%   0.89                 3.3
300/50             62    85%    95%    95%   0.88                 4.6

--- rank of first correct chunk, original (- = miss) ---
#  question                                               100   150   200   300
1  What is a business model?                                1     1     1     1
2  What is a value proposition?                             3     1     5     1
3  Why must you build a business model?                     1     1     1     1
4  What does switching costs mean as a business model       1     1     1     1
5  Why is it costly to be the pioneer in a new market       1     1     1     1
6  What is the formula for average total cost?              1     1     1     1
7  How do you calculate ARR from MRR?                       1     1     1     1
8  What are the four dimensions for classifying softw       -     1     -     -
9  What percentage of free users typically convert to       1     1     1     1
10 How do you tell an eCommerce business from a marke       1     2     1     1
11 What is the difference between a pipeline business       1     1     1     1
12 What commission range do marketplaces charge per t       1     1     1     1
13 What is the chicken-and-egg problem in marketplace       1     1     1     1
14 What are the pros and cons of SaaS?                      1     1     1     1
15 What is flat-rate pricing and what example is give       1     1     1     1
16 What is tiered usage pricing?                            1     1     1     1
17 What is outcome-based pricing and why is it emergi       1     1     1     1
18 What is the open core model and which companies ar       1     1     1     1
19 What are the three ways to segment customers?            1     1     1     3
20 What is the Veblen effect?                               1     1     2     3

--- misses, original (rank worse than 3) ---
[100] Q8 What are the four dimensions for classifying software business models?  (correct page [11])
      Lecture 3.pdf pages 15-17
      Lecture 3.pdf pages 12-13
      Lecture 3.pdf pages 1-3
[200] Q2 What is a value proposition?  (correct page [4, 39])
      Lecture 1.pdf pages 28-29
      Lecture 3.pdf pages 5-6
      Lecture 3.pdf pages 55-56
[200] Q8 What are the four dimensions for classifying software business models?  (correct page [11])
      Lecture 3.pdf pages 12-15
      Lecture 3.pdf pages 1-5
      Lecture 3.pdf pages 21-24
[300] Q8 What are the four dimensions for classifying software business models?  (correct page [11])
      Lecture 3.pdf pages 12-17
      Lecture 3.pdf pages 1-5
      Lecture 3.pdf pages 19-24

=== SUMMARY: paraphrased questions (10) ===
chunk/overlap  chunks    R@1    R@3    R@5    MRR   avg pages in top3
100/20            193    70%    90%   100%   0.82                 2.1
150/30            128    60%   100%   100%   0.77                 2.8
200/40             98    70%    90%   100%   0.81                 3.3
300/50             62    50%    70%   100%   0.65                 4.7

--- rank of first correct chunk, paraphrased (- = miss) ---
#  question                                               100   150   200   300
1  How do companies earn money from users who pay not       2     3     3     4
2  Why should a startup test its idea on paper before       1     2     2     3
3  Is it smart to be the first company in a brand-new       2     2     1     5
4  Which expenses stay the same no matter how many un       1     1     1     1
5  How much money can I expect to receive every year        1     1     1     1
6  Why would a customer stay with a vendor even when        5     3     4     5
7  What is the danger of buyers and sellers going aro       1     1     1     1
8  Which pricing approach charges customers based on        1     1     1     1
9  How can a company that gives its source code away        1     1     1     2
10 Why do shops price things at $19.99 instead of $20       1     1     1     1

--- misses, paraphrased (rank worse than 3) ---
[100] Q6 Why would a customer stay with a vendor even when a cheaper one exists?  (correct page [6, 13])
      Lecture 3.pdf pages 27-28
      Lecture 3.pdf pages 39-39
      Lecture 3.pdf pages 40-41
[200] Q6 Why would a customer stay with a vendor even when a cheaper one exists?  (correct page [6, 13])
      Lecture 3.pdf pages 27-29
      Lecture 3.pdf pages 39-40
      Lecture 3.pdf pages 40-41
[300] Q1 How do companies earn money from users who pay nothing?  (correct page [14, 15])
      Lecture 3.pdf pages 23-27
      Lecture 2.pdf pages 42-45
      Lecture 1.pdf pages 20-24
[300] Q3 Is it smart to be the first company in a brand-new market?  (correct page [7])
      Lecture 1.pdf pages 46-50
      Lecture 2.pdf pages 9-12
      Lecture 2.pdf pages 35-40
[300] Q6 Why would a customer stay with a vendor even when a cheaper one exists?  (correct page [6, 13])
      Lecture 3.pdf pages 40-43
      Lecture 3.pdf pages 26-29
      Lecture 1.pdf pages 26-29
```

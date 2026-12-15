# How to Write a Solution?

As a member of olympiads of different levels, from the "local inside of school olympiad" level to international olympiads, I saw some writing mistakes leading to losing points, energy, and time. These pieces of advice could help improve that.

### Easy advice

1. **Don't write your opinion on anything.** Sometimes it is funny to read an opinion of an olympiad participant, but that creates biased thoughts about the author of a text. If a jury member sees the comment, "I couldn't solve it, it is too hard," or "I tried, but nothing came out, sorry," nobody will read your solution to save time. What if it was right or had some proven statements that cost points? Just statements and their proofs. You can write down your ideas if that is the best that you've got, but usually, there are no points for just ideas without realizations.

2. **Write down every fact and method that you found.** Don't leave them in a draft part of the notebook. They could cost 1-2 points, but judges don't have to look at that.

   > **Bad:** the page has one line, "$AM = MN$", and nothing else.
   >
   > **Good:** I found fact1 and fact2, here are the proofs. And I think this method could help to continue the solution.

3. **Name objects or actions in a way you would not confuse.** Choose words that have very different spellings and opposite meanings.

   > **Bad:** Let's call this object pen and that object pencil.
   >
   > **Good:** Let's call this object pen and that object Shrek.

### Advanced advice

1. **Indicate first that you are going to prove the fact.** You want to make the text clear and easy for the jury member. Don't throw the jury in the middle of your thoughts. If you want to describe something or prove something requiring at least several sentences, tell about your plan first.

   Example:

   > I am going to prove the next fact.
   >
   > **Lemma 1:** blah blah blah.
   >
   > **Proof:** Let's assume that blah blah blah is not true...
   >
   > Now we see that Lemma 1 is proven.
   >
   > Now, I am going to prove the next fact.
   >
   > **Lemma 2:** blah2 blah2 blah2.
   >
   > **Proof:** ...

2. **Use the words "likewise", "analogically", and "the same way" very carefully.** Let's think about why we use them. These words are useful for copying part of the text, replacing some words, and then pasting it.

   Let's look at that problem as an example:

   > It is given a triangle $ABC$ with height $BH = 6$. It is known that $AH = 5$, $AC = 7$, find the area of triangle $BCH$.

   If I write the solution like that:

   > **Case 1:** the angle $A$ is less than 90 degrees.
   >
   > <img src="../ru/img/14_case1.png" style="width:85%">
   >
   > I count the area of triangle $BCH$ with some method1.
   >
   > ---
   >
   > **Case 2:** the angle $A$ is greater than 90 degrees.
   >
   > <img src="../ru/img/14_case2.png" style="width:85%">
   >
   > Analogically, I count the area of triangle $BCH$ with method1.

   What it means is I copy the text of method1 and paste it again.

   Imagine it as computer programming, where you describe the algorithm (the method1), and then you can use this algorithm the second time without rewriting it.

   But copy-pasting doesn't work in this example.

   In the first case, method1 contains calculating $CH$: $CH = AC - AH = 2$.

   If we copy-paste that, that means in the second case, $CH$ would be 2 as well, instead of 12.

3. **Be careful with induction.** Don't write it like that:

   > The problem works for $n = 3$. Here is the proof: ...
   >
   > Using that, we can prove that the problem works for $n = 4$. Here is the proof: ...
   >
   > Analogically, we can continue increasing the numbers, which means the problem works for all numbers.

   The word "analogically" means we copy-paste the text without proper changes. So technically, the problem is solved for only small numbers. There is no description of what happens to larger numbers. To make it work for all numbers, we need just one simple addition: a description of what to change from the original text before pasting.

   > The problem works for $n = 2, 3$. Here is the proof: ...
   >
   > Consider the problem works for $n = k$. Using that, we can prove that it works for $n = k+1$. Here is the proof: ...
   >
   > Analogically, we can continue increasing the numbers, which means the problem works for all numbers.

   The difference is in using the numbers $k$ and $k+1$ instead of 3 and 4. Numbers $k$ and $k+1$ are not just numbers but formulas which can be interpreted as any positive integer number. But 3 and 4 can't be interpreted as other numbers.

At the end of the day, writing the solution is not something you should scare off. It is not a form of art where you have to make it look beautiful, engaging, or something. Your task is just not to lose points and write the solution as fast as possible. Be careful with cases and naming, so that you won't confuse yourself, and you'll be good.

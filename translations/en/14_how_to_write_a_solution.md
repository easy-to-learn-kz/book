# How to Write a Solution?

As a participant in olympiads of different levels, from "local in-school olympiads" to international ones, I have seen writing mistakes that lead to losing points, energy, and time. These pieces of advice can help you avoid them.

### Easy advice

1. **Don't write your opinion on anything.** Sometimes it is funny to read an olympiad participant's opinion, but it biases the reader against the author of the text. If a jury member sees the comment, "I couldn't solve it, it is too hard," or "I tried, but nothing came out, sorry," nobody will read your solution to save time. What if it was right or had some proven statements that are worth points? Just statements and their proofs. You can write down your ideas if that is the best that you've got, but usually, there are no points for ideas without their realization.

2. **Write down every fact and method that you found.** Don't leave them in the draft part of the notebook. They could be worth 1-2 points, but the judges don't have to look at the draft.

   > **Bad:** the page has one line, "$AM = MN$", and nothing else.
   >
   > **Good:** I found fact1 and fact2, here are the proofs. And I think this method could help to continue the solution.

3. **Name objects and actions in a way that you won't confuse them.** Choose words that are spelled very differently and have very different meanings.

   > **Bad:** Let's call this object pen and that object pencil.
   >
   > **Good:** Let's call this object pen and that object Shrek.

### Advanced advice

1. **Say first that you are going to prove a fact.** You want to make the text clear and easy for the jury member. Don't throw the jury into the middle of your thoughts. If you want to describe something or prove something requiring at least several sentences, describe your plan first.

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

2. **Use the words "likewise", "analogously", and "in the same way" very carefully.** Let's think about why we use them. These words are useful for copying part of the text, replacing some words, and then pasting it.

   Let's look at this problem as an example:

   > Given a triangle $ABC$ with height $BH = 6$. It is known that $AH = 5$ and $AC = 7$. Find the area of triangle $BCH$.

   Suppose I write the solution like this:

   > **Case 1:** the angle $A$ is less than 90 degrees.
   >
   > <img src="../ru/img/14_case1.png" style="width:85%">
   >
   > I calculate the area of triangle $BCH$ with some method1.
   >
   > ---
   >
   > **Case 2:** the angle $A$ is greater than 90 degrees.
   >
   > <img src="../ru/img/14_case2.png" style="width:85%">
   >
   > Analogously, I calculate the area of triangle $BCH$ with method1.

   What this means is that I copy the text of method1 and paste it again.

   Imagine it as computer programming, where you describe the algorithm (the method1), and then you can use this algorithm a second time without rewriting it.

   But copy-pasting doesn't work in this example.

   In the first case, method1 includes calculating $CH$: $CH = AC - AH = 2$.

   If we copy-paste that, then in the second case $CH$ would be 2 as well, instead of 12.

3. **Be careful with induction.** Don't write it like this:

   > The problem works for $n = 3$. Here is the proof: ...
   >
   > Using that, we can prove that the problem works for $n = 4$. Here is the proof: ...
   >
   > Analogously, we can continue increasing the numbers, which means the problem works for all numbers.

   The word "analogously" means we copy-paste the text without proper changes. So technically, the problem is solved only for small numbers. There is no description of what happens with larger numbers. To make it work for all numbers, we need just one simple addition: a description of what to change from the original text before pasting.

   > The problem works for $n = 2, 3$. Here is the proof: ...
   >
   > Suppose the problem works for $n = k$. Using that, we can prove that it works for $n = k+1$. Here is the proof: ...
   >
   > Analogously, we can continue increasing the numbers, which means the problem works for all numbers.

   The difference is in using the numbers $k$ and $k+1$ instead of 3 and 4. $k$ and $k+1$ are not just numbers but formulas that can stand for any positive integer. But 3 and 4 can't be interpreted as other numbers.

At the end of the day, writing the solution is not something you should be scared of. It is not a form of art where you have to make it look beautiful, engaging, or anything like that. Your task is just not to lose points and write the solution as fast as possible. Be careful with cases and naming, so that you won't confuse yourself, and you'll be good.

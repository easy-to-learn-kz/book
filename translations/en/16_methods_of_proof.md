# Methods of Proof

There are different ways to prove things. It's like football: you can score with a header, from a penalty or from a free kick, and any of them counts. Here are the main techniques you will need.

### Direct proof

> The most honest way. You take what you already know for sure: definitions, axioms, theorems proved earlier. And step by step you go from the condition to the answer. No tricks.
>
> **Example:** the sum of two odd numbers is always even.
>
> An odd number is 1 more than some even number. So our numbers can be written as $2a+1$ and $2b+1$, where $a$ and $b$ are integers. Add them:
>
> $$(2a+1)+(2b+1) = 2a+2b+2$$
>
> $$= 2(a+b+1).$$
>
> We got a number that is divisible by 2. That is exactly the definition of an even number. Done.

### Proof by mathematical induction

> Imagine a long row of dominoes. For all of them to fall, two things are enough: the first one falls, and each falling domino knocks over the next one. Statements about a natural number $n$ work the same way. You check the statement for $n=1$ (this is the base case). Then you prove: if it is true for some $n=k$, then it is also true for $n=k+1$ (this is the inductive step). That's it, it is true for all $n$.
>
> **Example:** $1+3+5+\ldots+(2n-1) = n^2$.
>
> Base case: for $n=1$ the left side is the single number $1$, the right side is $1^2=1$. They match.
>
> Inductive step: suppose that for $n=k$ it is already true that $1+3+\ldots+(2k-1) = k^2$. For $n=k+1$ one more odd number is added to the sum, $2(k+1)-1 = 2k+1$. Then
>
> $$1+3+\ldots+(2k-1)+(2k+1) =$$
>
> $$= k^2+2k+1 = (k+1)^2.$$
>
> It is true for $k+1$ as well: the domino has fallen. Induction is covered in detail, with lots of problems, in the chapter "Induction in Number Theory".

### Proof by contraposition

> Sometimes the statement "if $p$, then $q$" is inconvenient to prove. Then you can prove a different one: "if not $q$, then not $p$". This is the same statement, just turned inside out. For example, "if you are in Almaty, then you are in Kazakhstan" and "if you are not in Kazakhstan, then you are not in Almaty" are true or false at the same time.
>
> **Example:** if $n^2$ is even, then $n$ is even.
>
> Directly it is awkward: it is not clear how to "pull" $n$ out of $n^2$. Let's prove the other way round: if $n$ is odd, then $n^2$ is also odd. Let $n=2k+1$. Then $n^2 = 4k^2+4k+1 = 2(2k^2+2k)+1$, which is an odd number. So the original statement is true.

### Proof by contradiction

> Want to prove that something is true? Assume that it is false and keep reasoning honestly. If at the end you get nonsense (for example, $1$ is divisible by $3$), then the assumption was false. And since it is false, what we wanted is true.
>
> **Example:** there are infinitely many primes. This is Euclid's argument, and it is more than two thousand years old.
>
> Suppose there are finitely many primes, and here they all are: $p_1, p_2, \ldots, p_k$. Consider the number
>
> $$N = p_1 \cdot p_2 \cdot \ldots \cdot p_k + 1.$$
>
> It is greater than $1$, so it has at least one prime divisor $p$. But our list contains all the primes, so $p$ equals one of $p_1, \ldots, p_k$. Then $p$ divides the product $p_1 \cdot \ldots \cdot p_k$ and divides $N$, so it divides their difference, that is, $1$. A prime cannot divide $1$. Contradiction, so there are infinitely many primes.
>
> Careful, a common mistake: $N$ itself does not have to be prime. For example,
>
> $$2 \cdot 3 \cdot 5 \cdot 7 \cdot 11 \cdot 13 + 1 = 30031,$$
>
> and $30031 = 59 \cdot 509$. All that matters to us is that $N$ has a prime divisor that is not in the list. Another version of this proof is in the chapter "Basics of Number Theory".

### Proof by construction

> To prove that something exists, the easiest way is to show it. Like in an argument of the "bet you that doesn't exist?" kind: you just take it out and put it on the table.
>
> **Example:** there are five consecutive composite numbers. Here they are: $6!+2, 6!+3, 6!+4, 6!+5, 6!+6$, that is, $722, 723, 724, 725, 726$. The number $6! = 720$ is divisible by $2, 3, 4, 5, 6$, so $6!+2$ is divisible by $2$, $6!+3$ by $3$, and so on.
>
> Statements of the form "all objects are like this" are disproved in the same way. One counterexample is enough. Someone says that $n^2+n+41$ is prime for every natural $n$? Check $n=40$: $40^2+40+41 = 40 \cdot 41 + 41 = 41^2$. Not prime, end of argument.
>
> This is how Liouville proved in the 19th century that transcendental numbers exist: he simply presented such a number.

### Proof by exhaustion

> You split the problem into a finite number of cases and deal with each one separately. The main thing is not to forget a single case.
>
> **Example:** the square of an integer leaves a remainder of $0$ or $1$ when divided by $3$, but never $2$.
>
> Every integer $n$ has the form $3k$, $3k+1$ or $3k+2$. Let's go through all three cases:
>
> Case $n=3k$, remainder $0$:
>
> $$(3k)^2 = 9k^2 = 3 \cdot 3k^2.$$
>
> Case $n=3k+1$, remainder $1$:
>
> $$(3k+1)^2 = 9k^2+6k+1 =$$
>
> $$= 3(3k^2+2k)+1.$$
>
> Case $n=3k+2$, also remainder $1$:
>
> $$(3k+2)^2 = 9k^2+12k+4 =$$
>
> $$= 3(3k^2+4k+1)+1.$$
>
> There are no other cases, and the statement is proved.
>
> Sometimes there are very many cases. The four color theorem was proved in 1976 by going through almost two thousand cases (1936 of them), and most of the checking was done by a computer. Many mathematicians were outraged at the time: how do you check the check? Later the number of cases was reduced to 633, but it still cannot be done without a computer. At an olympiad you won't have a computer, so try to keep the number of cases small.

### Combinatorial proof

> To prove that two expressions are equal, you can show that they count the same thing, just in different ways. If the answer is the same, the expressions are equal.
>
> **Example:** $\binom{n}{0} + \binom{n}{1} + \ldots + \binom{n}{n} = 2^n$.
>
> In how many ways can you choose a team from $n$ people (the empty team counts too)?
>
> Way 1: each person either joins the team or doesn't. Two options for each person, $2^n$ in total.
>
> Way 2: first decide how many people will be on the team. There are exactly $\binom{n}{k}$ teams of $k$ people. Add these up over all $k$ from $0$ to $n$ and you get the left side.
>
> We counted the same thing in two ways, so the answers are equal.
>
> Another technique is to build a one-to-one pairing (a bijection) between two sets. For example, $\binom{n}{k} = \binom{n}{n-k}$, because choosing $k$ people who join the team is the same as choosing the $n-k$ people who stay out. More problems like this are in the chapter "The Binomial Theorem and Binomial Coefficients".

### Nonconstructive proof

> Sometimes you can prove that the object you need exists, yet never find out which one it is. Like knowing that your keys are somewhere in the apartment, but not knowing exactly where. Such proofs often go by contradiction: we assume the object does not exist and arrive at a contradiction.
>
> **Example:** among any $11$ integers there are two whose difference is divisible by $10$.
>
> There are only $10$ possible remainders when dividing by $10$: from $0$ to $9$. There are $11$ numbers, so some two of them have the same remainder. Their difference is divisible by $10$. We don't know which two numbers these are, but we know they exist. This is the pigeonhole principle, and there is a separate chapter about it, "Pigeonhole Principle".

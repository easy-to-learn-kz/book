# The Structure of the Solution

You may be familiar with the situation when you fool yourself while solving a problem. It seems like your logic is OK and there are no mistakes in the arithmetic, but somehow you come to an absurd statement like "the sum of all angles of this triangle is 170 degrees" or "$2xy > x^2 + y^2$". Everyone does that, and it is pretty embarrassing. However, if you find yourself in this situation, you are lucky, because the absurd statement tells you straight away that there is a mistake somewhere. Just go and find the mistake, or start the solution from the beginning.

Worse is when you make a logical mistake, but you don't meet any absurd statements, and it seems like you solved the problem, so you leave it like that. And after the olympiad, you get 0 points for this problem. Or, in rare situations, you can get the full 7 points for a wrong solution if the members of the jury also didn't notice the logical mistake. But it is possible only if you are participating in a really bad olympiad with an incompetent jury, or in a prestigious international olympiad with a very hard problem that the jury doesn't have enough time to check properly. Let's call this kind of mistake an "invisible mistake".

There is a way to prevent this situation. First, we need to get to know the following two words: **sufficiency** and **necessity**. They serve as a logical connection between your statements.

Runie is my cat. Let's consider two statements:

> $A$ := this animal is Runie.
>
> $B$ := this animal is a cat.

From two statements $A$ and $B$, we can form a new statement that reads, "If $A$, then $B$." It is called an **implication** and is denoted $A \Rightarrow B$. In our example, the implication looks like this:

> $A \Rightarrow B$ := If this animal is Runie, then it is a cat.

This statement is true. Indeed, Runie is a special case of a cat.

We can form the reverse implication:

> $B \Rightarrow A$ := If this animal is a cat, then it is Runie.

This statement is false. Of course, an arbitrary cat does not have to be Runie at all.


> **Definition.** Let the implication $A \Rightarrow B$ be true. Then $B$ is called a **necessary condition** for $A$; at the same time, $A$ is called a **sufficient condition** for $B$.

Let's take a closer look at the implication:

1. By definition, we can see that being a cat is a necessary condition for being Runie. This means that in order for an animal to be Runie, it must also be a cat. Basically, if an animal is classified as Runie, then it must meet the requirement of being a cat. It can't be anything other than a cat.
2. On the other hand, being Runie is a sufficient condition for being a cat. This means that if an animal is Runie, then it is definitely a cat as well.

In a mathematical text, there are expressions used to express the necessary condition: "only if" and "only in the case when".

For example:

> "A quadrilateral is a square only if it is a rhombus."
>
> "A quadrilateral is a square only in the case when it is a rhombus."

Yes, we just changed the words animal, cat, and Runie to the words quadrilateral, rhombus, and square. Take a moment to confirm that these sentences are accurate and check that I have not misled you in any way.

There is an expression used to express the sufficient condition: "if ... then".

For example:

> "If a quadrilateral is a square, then it is a rhombus."

Some mathematical statements have the form of necessary and sufficient conditions at the same time. The equivalence of statements is described by the expressions "necessary and sufficient" and "if and only if":

> "For a triangle to be right-angled, it is necessary and sufficient that the sum of the squares of its two sides is equal to the square of the third side."
>
> "A triangle is right-angled if and only if the sum of the squares of its two sides is equal to the square of the third side."

If you understand the difference between necessity and sufficiency, then it is time to get to know the structure of a thought process. If you strictly follow this structure, it will help you find invisible mistakes.

<img src="../ru/img/13_structure.svg" style="width:100%" alt="Diagram: the condition, statements and the answer, connected by arrows">

The solution has to be built from statements, the main points (the circles in the diagram). Every statement must be proven, as we talked about in the chapter "Why do we prove?". And the bricks should be connected to each other with sufficiency and necessity.

Here is an example. Let's prove that $\sqrt{2}$ cannot be written as a fraction. We break the solution into bricks and put arrows between them. The arrow $A \Rightarrow B$ means "if $A$, then $B$": brick $A$ is sufficient for $B$, and $B$ is necessary for $A$.

**Brick 1.** Assume the contrary: $\sqrt{2} = \dfrac{p}{q}$, where the fraction is irreducible.

$\Rightarrow$ (square both sides and multiply by $q^2$)

**Brick 2.** $p^2 = 2q^2$, that is, $p^2$ is even.

$\Rightarrow$ (if $p$ were odd, then $p^2$ would also be odd)

**Brick 3.** $p$ is even, $p = 2l$.

$\Rightarrow$ (substitute into brick 2: $4l^2 = 2q^2$)

**Brick 4.** $q^2 = 2l^2$, so $q^2$ is even, and for the same reason as in the step to brick 3, $q$ is also even.

$\Rightarrow$

**Brick 5.** $p$ and $q$ are both even, so the fraction $\dfrac{p}{q}$ can be reduced by 2. This contradicts brick 1. So the assumption is false, and $\sqrt{2}$ cannot be written as a fraction.

The most dangerous place here is the arrow from brick 2 to brick 3. It is easy to write "$p$ is even, so $p^2$ is even" and think that everything is fine. But this is an arrow in the opposite direction: it follows from $p$ being even that $p^2$ is even, and we need the other way round. Confusing the direction of an arrow is exactly that invisible mistake. So at every arrow ask yourself: "is this sufficiency or necessity? Which way does it go?"

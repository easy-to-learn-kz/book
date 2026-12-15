# Look for the Edge

Problem-solving always has two sides: what we feel (draft) and what we write (clean). In easy problems, the two sides match. In hard problems, our intuition turns off: we don't feel anything and don't write anything, so technically, the two sides match again. However, there is a third category of problems, where what we feel and what we write are different things: we feel that it has to be obvious and easy, but we don't know how to describe it. In this chapter, we will look at 3 problems of this kind and use a method that helps us describe everything.

> Several carpets are laid in a long narrow room (all carpets are parallel to the room, and we can assume that the width of each carpet is equal to the width of the room). Prove that it is possible to nail all these carpets to the floor with one nail if it is known that any two carpets overlap.
>
> <img src="../ru/img/19_corridor.svg" style="width:100%">

### Draft part, feel the solution

I don't want to just give you the solution; instead, let's create it together. That way you will see not just the clean part, but go through the whole process.

To understand why I said that the problem feels obvious, spend some time and try to draw the opposite of what the problem asks.

<img src="../ru/img/19_fig1.png" style="width:90%">

Now that we have failed to draw the opposite, it feels like the problem must be easy to solve. But how do we start the solution? The method is to start with the word **"most"**.

Most of what? We have 2 types of numbers here: the lengths of the carpets and the coordinates of their ends. There is nothing to do with lengths in this problem; they can be very different. Besides, if one of them is very short, we can just zoom in and make it feel normal. So we will go with the coordinates of the ends. The word "most" helped: now we know where to start, but choosing the idea is just the beginning.

The nail goes through the leftmost carpet and the rightmost carpet, so let's look at the common area of these two. The nail must be there.

<img src="../ru/img/19_fig2.png" style="width:90%">

What are those two orange lines? We need strict definitions. At this moment, we don't know exactly which definitions to give, but those definitions will decide our next moves. So we start with the most comfortable ones for us. Usually, the most comfortable ways work.

Let's pick these 2 orange lines so that the area between them is contained in every other carpet. And it turns out that this is the solution.

### Clean part, write the solution

Let's introduce a coordinate line. We look at all the right ends of the carpets and choose the one with the smallest coordinate; we call it the "smallest right point". Now, let's look at all the left ends of the carpets and choose the one with the biggest coordinate; we call it the "biggest left point".

<img src="../ru/img/19_fig3.png" style="width:90%">

By the condition, the carpets that these two points belong to must overlap. So the coordinate of the "biggest left point" is less than the coordinate of the "smallest right point". Every other carpet contains this common area by the definition of these points. So we can drive the nail into any point of this common area.

Problem from the Regional olympiad 2023, grade 9, Problem 2/6.

---

> Is it possible to arrange 1000 segments on a plane so that both ends of each segment rest on interior points of other segments?

### Draft part, feel the solution

We will go through the same process as in the previous problem. First, in order to feel the world of this problem, start with 5 segments and try to place them as the problem asks.

You really need to try; without that, there is no point in reading the solution further. Take your time, don't be lazy.

Now, when you have failed several times, you will start to feel why it doesn't work. But none of the first explanations that come to mind will work.

> "Every new segment doesn't make the problem smaller, it just makes it worse"

cannot be considered a solution. There is no proof of that statement. It only seems obvious, but it is impossible to prove. So let's use the method of this chapter and introduce a coordinate system and look for the "most".

### Clean part, write the solution

We introduce a coordinate system in such a way that the $Oy$ axis is not parallel to any of the segments. Let's find the leftmost point. Consider the end of a segment with the smallest abscissa among all ends of the segments. It is clear that this end cannot rest on an interior point of any of the segments. But by the condition, every end rests on an interior point of another segment. This is a contradiction, so 1000 segments cannot be arranged this way.

---

> Natural numbers are written in the cells of an infinite chessboard so that each number is equal to the arithmetic mean of four adjacent numbers: top, right, bottom, and left. Prove that all numbers are equal.
>

### Solution

Again we look for the "most". All the numbers are natural, and among natural numbers there is always a smallest one. Let $m$ be the smallest number on the board, written in cell $P$. Denote the four numbers adjacent to $P$ by $a$, $b$, $c$, $d$.

By the condition $m = \dfrac{a+b+c+d}{4}$, that is, $a+b+c+d = 4m$. But $m$ is the smallest, so $a \ge m$, $b \ge m$, $c \ge m$, $d \ge m$. If even one of these inequalities were strict, the sum $a+b+c+d$ would be greater than $4m$. So $a = b = c = d = m$.

It turns out that all the neighbors of cell $P$ are also equal to $m$, that is, they are also the smallest. For each of them we can repeat the same argument: their neighbors are also equal to $m$. In this way, step by step, we reach any cell of the board. So all the numbers are equal to $m$.

*Based on the article "Pravilo krainego" ("The Extremal Rule"), Kvant magazine, 1988, No. 9: http://kvant.mccme.ru/1988/09/pravilo_krajnego.htm*

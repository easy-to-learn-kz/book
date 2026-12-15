# Look for the Edge

Problem-solving always has two sides: what we feel (draft) and what we write (clean). In easy problems, the two sides match. In hard problems, our intuition turns off, we don't feel anything and don't write anything, so technically, two sides match again. However, there exists a third category of problems when what we feel and write are different things: we feel that it has to be obvious and easy, but we don't know how to describe it. In this chapter, we will look at 2 problems with that attitude, and we will use the method to help us describe everything.

> Several carpets are laid in a long narrow room (all carpets are parallel to the room, and we can assume that the width of each carpet is equal to the width of the room). Prove that it is possible to nail all these carpets to the floor with one nail if it is known that any two carpets intersect.
>
> <img src="../ru/img/19_corridor.svg" style="width:100%">

### Draft part, feel the solution

I don't want just to give you the solution; instead, let's create the solution together. So you can see not just the clean part, but you will go through the whole process.

To get why I said that the problem feels obvious, spend some time and try to draw the opposite of what the problem asks.

<img src="../ru/img/19_fig1.png" style="width:90%">

Now, when we fail to draw the opposite, it feels like the problem must be easy to solve. But how to start the solution? The method is to start with the word **"most"**.

Most of what? We have 2 types of numbers here: lengths and coordinates of the ends of the carpets. There is nothing to do with lengths in this problem, they can be very different. Besides if one of them is very short, we can just zoom in and make it feel normal. So we will go with the concept of coordinates of ends. That was helped by the word "most", now we know where to start, but choosing the idea is just the beginning.

The nail goes through the most left carpet and the most right carpet, then let's look at the common area of these two. The nail must be there.

<img src="../ru/img/19_fig2.png" style="width:90%">

What are those two orange lines? We need strict definitions. At that moment, we don't know exactly which definitions to give, but those definitions will decide our next moves. So we start with the most comfortable ones for us. Usually, the most comfortable ways work.

Let's pick these 2 orange lines in a way that the area between the 2 orange lines is contained by every other carpet. And it turns out that this is the solution.

### Clean part, write the solution

Let's create the coordinate line. We will look at all the right ends of lines and choose the one with the smallest coordinate, we call it the "smallest right point". Now, let's look at all the left ends of lines and choose the one with the biggest coordinate, we call it the "biggest left point".

<img src="../ru/img/19_fig3.png" style="width:90%">

The owner lines of these two points must intersect by the problem. So the coordinate of "biggest left point" < the coordinate of "smallest right point". Every other line contains this common area by definition of the points. So we can nail in any point of this common area.

Problem from Regional olympiad 2023, 9 grade, Problem 2/6

---

> Is it possible to arrange 1000 segments on a plane so that each segment with its ends abuts strictly inside the other segments?

### Draft part, feel the solution

We will go through the same process as in the previous chapter. First, in order to feel the world of this problem, start with 5 segments and try to place them as the problem asks.

You need to try actually, without that there is no point in reading the solution further. Take your time, don't be lazy.

Now, when you fail several times, you will start to build the feeling of why it doesn't work. But any of the first explanations we got in our head won't work.

> "Every new segment doesn't lower the size of the problem, it just gets worse"

can not be considered a solution. There is no proof of that statement. It only seems obvious, but it is impossible to prove. So let's use the method of this chapter and create a coordinate system and look for the Most.

### Clean part, write the solution

We introduce a coordinate system in such a way that the $Oy$ axis is not parallel to any of the segments. Let's find the most left point. Consider the end of a segment with the smallest abscissa among all ends of the segments. It is clear that this end cannot abut inside any of the segments.

---

> Natural numbers are written on the margins of an infinite chessboard so that each number is equal to the arithmetic mean of four adjacent numbers: top, right, bottom, and left. Prove that all numbers are equal.
>

### Solution

Again we look for the "most". All the numbers are natural, and among natural numbers there is always a smallest one. Let $m$ be the smallest number on the board, written in cell $P$. Denote the four numbers adjacent to $P$ by $a$, $b$, $c$, $d$.

By the condition $m = \dfrac{a+b+c+d}{4}$, that is, $a+b+c+d = 4m$. But $m$ is the smallest, so $a \ge m$, $b \ge m$, $c \ge m$, $d \ge m$. If even one of these inequalities were strict, the sum $a+b+c+d$ would be greater than $4m$. So $a = b = c = d = m$.

It turns out that all the neighbors of cell $P$ are also equal to $m$, that is, they are also the smallest. For each of them we can repeat the same argument: their neighbors are also equal to $m$. In this way, step by step, we reach any cell of the board. So all the numbers are equal to $m$.

*Based on the article "Pravilo krainego" ("The Extremal Rule"), Kvant magazine, 1988, No. 9: http://kvant.mccme.ru/1988/09/pravilo_krajnego.htm*

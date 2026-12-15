# The Number Pi

Since ancient times this number has attracted minds from all over the world. It appears both in nature and in human inventions. Computing it is considered a kind of mathematical competition, because it is a test of computing power. Of course, we are talking about the number pi.

### What is this number?

It is the ratio of the circumference of a circle (any circle!) to its diameter. That is, if you wrap a thread around a wheel and then stretch it out, it will be enough for 3.14159... such wheels.


That is why this number appears in the ancient world, for example in the Pyramid of Cheops at Giza: the perimeter of its base divided by its height is almost exactly $2\pi$. There is a hypothesis that this happened because the height and length were measured with a wheel.

### How was it computed?

As already mentioned, this number was known in Ancient Egypt. However, the accuracy was low: it was taken to be approximately $3.16$ (in the Rhind papyrus the area of a circle was computed as a square with side $\frac{8}{9}$ of the diameter), that is, only one digit after the decimal point was correct. Pi was also known in other ancient civilizations, but there was no exact method for determining it.

The revolution was made by the Greek scientist Archimedes. He proposed inscribing a hexagon in a circle of diameter 1, circumscribing another one around it, and computing their perimeters. The perimeter of the larger hexagon was greater than pi, and that of the smaller one was less. By computing the perimeters of these polygons, he bounded pi from below and from above. This operation could be repeated with polygons with more sides, and the accuracy of the estimate grew.


He went up to a 96-gon and brought the accuracy to $\dfrac{223}{71} < \pi < \dfrac{22}{7}$.

This method would be used for almost 18 centuries(!), and the accuracy would be brought to 38 digits after the decimal point by drawing polygons with $10^{40}$ sides. Isaac Newton put an end to this madness by finding a new method.

### Isaac Newton's method

Isaac Newton was interested in binomial coefficients and Pascal's triangle. You can read about Pascal's triangle in the chapter "Pascal's Triangle". First he raised $1+x$ to a negative power, that is, he divided: $(1+x)^{-1} = \dfrac{1}{1+x}$. By the binomial theorem the result should be the sum

$$1 + (-1)x + \frac{(-1)(-2)}{2!}x^2 + \frac{(-1)(-2)(-3)}{3!}x^3 + \ldots = 1 - x + x^2 - x^3 + \ldots$$

The only inaccuracy of this function is that it goes on forever! No term will contain a factor of 0, which means none of them will become zero. But this series is correct! If you multiply both sides of the equality by $(1+x)$, all the terms cancel each other out!

$$\frac{1}{1+x}\cdot(1+x) = (1 - x + x^2 - x^3 + \ldots)\cdot(1+x)$$

$$1 = (1 - x + x^2 - x^3 + \ldots) + (x - x^2 + x^3 - \ldots)$$

$$1 = 1$$

> **Digression.** It also followed from this that Pascal's triangle can be extended upward!
>
> If you use the coefficients to extend it, row $-1$ will consist of alternating $-1$ and $1$, and the row before it will look as in the picture.
>
> The most interesting thing is that the absolute values of the numbers in the new triangle coincide with the values of the original triangle, only rotated by 120 degrees.

This proof was enough for Newton. It followed from it that the powers do not have to be natural numbers! He kept playing with powers and decided to raise $(1+x)$ to the power $\frac12$, that is, to take the square root. Using the formula, he derived this expression:

$$\sqrt{1+x} = 1 + 0.5\,x + \frac{0.5\,(0.5-1)}{2!}x^2 + \frac{0.5\,(0.5-1)(0.5-2)}{3!}x^3 + \ldots$$

He was interested in the root because the equation of the unit circle is

$$x^2 + y^2 = 1,$$

or, if we express $y$:

$$y = \sqrt{1-x^2}.$$

This is the equation of the upper half of the circle.

He already knew the formula for the root, so he applied it, substituting $-x^2$ for $x$:

$$y = 1 - \frac12 x^2 - \frac18 x^4 - \frac{1}{16} x^6 - \frac{5}{128} x^8 - \ldots$$

If we take the integral from 0 to 1, we get the area under the graph, and in this case (remember that this is the formula of the upper half of the unit circle) it is $\pi/4$!

So:

$$\frac{\pi}{4} = x - \frac12\cdot\frac{x^3}{3} - \frac18\cdot\frac{x^5}{5} - \frac{1}{16}\cdot\frac{x^7}{7} - \frac{5}{128}\cdot\frac{x^9}{9} - \ldots, \quad \text{where } x = 1.$$

That is, our cherished pi was reduced to adding rational numbers!

Newton went further and sped up the computation even more by taking the integral from zero to one half: this way the terms of the series decrease much faster. The area of the shaded region consists of a 30-degree sector and a right triangle with legs $\frac12$ and $\frac{\sqrt3}{2}$, that is, it equals $\dfrac{\pi}{12} + \dfrac{\sqrt3}{8}$.


With this, pi can be expressed:

$$\frac{\pi}{12} + \frac{\sqrt3}{8} = x - \frac12\cdot\frac{x^3}{3} - \frac18\cdot\frac{x^5}{5} - \frac{1}{16}\cdot\frac{x^7}{7} - \frac{5}{128}\cdot\frac{x^9}{9} - \ldots, \quad \text{where } x = \frac12.$$

Surprisingly, this method is incredibly accurate! Just the first 5 terms are enough to get pi to within 0.0001! What used to take years could now be computed in days, and nobody circumscribed polygons around a circle or inscribed them in it anymore.

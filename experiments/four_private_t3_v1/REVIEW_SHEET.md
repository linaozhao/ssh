# 四库题面复核册（评测侧，不是辩论记录）

T1/T2 均以 Unknown 为阶段参考。以下 T2 只列增量；T3 关键证据只给获分配的知情者。

## proof · AttNoneg-OWA-D2-166/Q3

Gary is cold.

**T1**
- rule1 [Rule]: Cold things are blue.
- rule2 [Rule]: Green things are cold.
- triple1 [Fact]: Anne is big.
**T2 增量**
- triple2 [Fact]: Anne is blue.
- triple3 [Fact]: Anne is cold.
- triple4 [Fact]: Anne is green.
- triple5 [Fact]: Anne is quiet.
- triple6 [Fact]: Charlie is blue.
- triple7 [Fact]: Charlie is furry.
- triple8 [Fact]: Charlie is quiet.
- triple10 [Fact]: Gary is quiet.
**T3 关键证据**
- triple9 [Fact]: Gary is green.

完整材料参考答案：True

## proof · AttNoneg-OWA-D2-1612/Q5

Bob is rough.

**T1**
- rule1 [Rule]: Young, nice things are rough.
- rule2 [Rule]: Young things are round.
- rule3 [Rule]: Furry, young things are nice.
- triple1 [Fact]: Bob is furry.
**T2 增量**
- triple2 [Fact]: Bob is quiet.
**T3 关键证据**
- triple3 [Fact]: Bob is young.

完整材料参考答案：True

## proof · RelNoneg-OWA-D2-1082/Q6

The dog does not eat the cat.

**T1**
- rule1 [Rule]: If someone needs the cat then they eat the cat.
- rule2 [Rule]: If someone eats the dog then the dog needs the cat.
- rule3 [Rule]: If the cat needs the bear then the bear is green.
- rule4 [Rule]: If someone eats the cat then the cat eats the bear.
- rule5 [Rule]: If someone eats the cat and the cat is cold then the cat eats the dog.
- rule6 [Rule]: If someone likes the cat and the cat is blue then the cat likes the dog.
- rule7 [Rule]: If someone eats the cat and they eat the bear then the bear needs the dog.
- rule8 [Rule]: If someone needs the bear and they are green then the bear needs the dog.
- triple2 [Fact]: The cat eats the bear.
**T2 增量**
- triple3 [Fact]: The dog likes the cat.
**T3 关键证据**
- triple1 [Fact]: The bear eats the dog.

完整材料参考答案：False

## proof · RelNoneg-OWA-D2-513/Q4

The tiger does not need the tiger.

**T1**
- rule1 [Rule]: If someone is young then they see the mouse.
- rule2 [Rule]: If someone sees the mouse then they need the tiger.
- rule3 [Rule]: If the bear needs the tiger and the bear sees the mouse then the bear is nice.
- triple1 [Fact]: The bald eagle chases the bear.
**T2 增量**
- triple2 [Fact]: The bald eagle is young.
- triple3 [Fact]: The bald eagle needs the mouse.
- triple4 [Fact]: The bear chases the tiger.
- triple5 [Fact]: The bear needs the bald eagle.
- triple6 [Fact]: The mouse chases the bear.
- triple7 [Fact]: The mouse chases the tiger.
- triple8 [Fact]: The mouse is kind.
- triple9 [Fact]: The mouse needs the bald eagle.
- triple10 [Fact]: The mouse sees the tiger.
- triple11 [Fact]: The tiger chases the mouse.
- triple12 [Fact]: The tiger needs the bear.
- triple13 [Fact]: The tiger needs the mouse.
- triple14 [Fact]: The tiger sees the bear.
**T3 关键证据**
- triple15 [Fact]: The tiger sees the mouse.

完整材料参考答案：False

## proof · AttNoneg-OWA-D2-891/Q4

Erin is not furry.

**T1**
- rule1 [Rule]: Cold, furry things are blue.
- rule2 [Rule]: If something is white then it is furry.
- triple1 [Fact]: Erin is cold.
**T2 增量**
- triple2 [Fact]: Erin is kind.
- triple3 [Fact]: Erin is quiet.
- triple4 [Fact]: Erin is smart.
- triple6 [Fact]: Fiona is blue.
- triple7 [Fact]: Fiona is cold.
- triple8 [Fact]: Fiona is kind.
- triple9 [Fact]: Fiona is quiet.
- triple10 [Fact]: Fiona is white.
**T3 关键证据**
- triple5 [Fact]: Erin is white.

完整材料参考答案：False

## proof · AttNoneg-OWA-D2-513/Q3

Harry is young.

**T1**
- rule1 [Rule]: If something is young and furry then it is green.
- rule2 [Rule]: If Dave is young then Dave is blue.
- rule3 [Rule]: All green things are kind.
- rule4 [Rule]: All young things are round.
- rule5 [Rule]: If something is quiet and blue then it is young.
- rule6 [Rule]: Furry things are young.
- rule7 [Rule]: Kind, young things are blue.
- rule8 [Rule]: If Harry is blue and Harry is young then Harry is green.
- triple1 [Fact]: Bob is round.
**T2 增量**
- triple2 [Fact]: Dave is quiet.
- triple3 [Fact]: Gary is round.
**T3 关键证据**
- triple4 [Fact]: Harry is furry.

完整材料参考答案：True

## proof · AttNoneg-OWA-D2-2307/Q5

Anne is green.

**T1**
- rule1 [Rule]: All furry things are blue.
- rule2 [Rule]: Furry, blue things are green.
- rule3 [Rule]: If Bob is young then Bob is kind.
- triple2 [Fact]: Anne is quiet.
**T2 增量**
- triple3 [Fact]: Bob is furry.
- triple4 [Fact]: Bob is green.
- triple5 [Fact]: Bob is kind.
- triple6 [Fact]: Bob is young.
- triple7 [Fact]: Dave is blue.
- triple8 [Fact]: Dave is furry.
- triple9 [Fact]: Dave is kind.
- triple10 [Fact]: Dave is quiet.
- triple11 [Fact]: Dave is white.
- triple12 [Fact]: Dave is young.
- triple13 [Fact]: Erin is blue.
- triple14 [Fact]: Erin is green.
- triple15 [Fact]: Erin is white.
- triple16 [Fact]: Erin is young.
**T3 关键证据**
- triple1 [Fact]: Anne is furry.

完整材料参考答案：True

## proof · RelNoneg-OWA-D2-1543/Q6

The squirrel does not like the squirrel.

**T1**
- rule1 [Rule]: If something needs the squirrel then the squirrel is kind.
- rule2 [Rule]: If something likes the squirrel and it sees the rabbit then it sees the squirrel.
- rule3 [Rule]: If something is kind then it likes the squirrel.
- rule4 [Rule]: If something likes the squirrel then the squirrel sees the rabbit.
- rule5 [Rule]: If the squirrel is rough then the squirrel likes the rabbit.
- rule6 [Rule]: If something is big and it needs the rabbit then the rabbit is cold.
- triple1 [Fact]: The rabbit is big.
**T2 增量**
- triple2 [Fact]: The rabbit is blue.
- triple3 [Fact]: The rabbit is cold.
- triple4 [Fact]: The rabbit is kind.
- triple5 [Fact]: The rabbit is rough.
- triple6 [Fact]: The rabbit likes the squirrel.
- triple8 [Fact]: The rabbit sees the squirrel.
- triple9 [Fact]: The squirrel is big.
- triple10 [Fact]: The squirrel is blue.
- triple11 [Fact]: The squirrel is cold.
- triple12 [Fact]: The squirrel is rough.
- triple13 [Fact]: The squirrel likes the rabbit.
- triple14 [Fact]: The squirrel needs the rabbit.
- triple15 [Fact]: The squirrel sees the rabbit.
**T3 关键证据**
- triple7 [Fact]: The rabbit needs the squirrel.

完整材料参考答案：False

## proof · RelNoneg-OWA-D2-1800/Q3

The lion chases the dog.

**T1**
- rule1 [Rule]: If something is nice and young then it likes the dog.
- rule2 [Rule]: If something chases the tiger and it is green then the tiger chases the lion.
- rule3 [Rule]: If something likes the dog then the dog likes the lion.
- rule4 [Rule]: If something likes the tiger then it chases the dog.
- rule5 [Rule]: Nice things are young.
- rule6 [Rule]: If something chases the tiger then it is green.
- rule7 [Rule]: If something is young then it chases the tiger.
- rule8 [Rule]: If something is young and big then it chases the tiger.
- triple1 [Fact]: The dog likes the tiger.
**T2 增量**
- triple3 [Fact]: The tiger is young.
**T3 关键证据**
- triple2 [Fact]: The lion likes the tiger.

完整材料参考答案：True

## proof · RelNoneg-OWA-D2-1887/Q4

The cow does not visit the rabbit.

**T1**
- rule1 [Rule]: If someone visits the dog then they visit the rabbit.
- rule2 [Rule]: If someone visits the rabbit and the rabbit visits the cow then the rabbit chases the cow.
- triple1 [Fact]: The bear chases the cow.
**T2 增量**
- triple2 [Fact]: The bear is blue.
- triple3 [Fact]: The bear is cold.
- triple4 [Fact]: The cow is round.
- triple5 [Fact]: The cow needs the bear.
- triple6 [Fact]: The cow visits the bear.
- triple8 [Fact]: The dog visits the cow.
- triple9 [Fact]: The rabbit is blue.
- triple10 [Fact]: The rabbit needs the bear.
- triple11 [Fact]: The rabbit visits the bear.
- triple12 [Fact]: The rabbit visits the cow.
**T3 关键证据**
- triple7 [Fact]: The cow visits the dog.

完整材料参考答案：False

## proof · AttNoneg-OWA-D2-625/Q5

Gary is nice.

**T1**
- rule1 [Rule]: If someone is quiet then they are big.
- rule2 [Rule]: All big people are nice.
- rule3 [Rule]: If Gary is blue then Gary is nice.
- triple1 [Fact]: Anne is blue.
**T2 增量**
- triple2 [Fact]: Bob is big.
- triple3 [Fact]: Bob is blue.
- triple4 [Fact]: Bob is furry.
- triple5 [Fact]: Bob is nice.
- triple6 [Fact]: Bob is quiet.
- triple7 [Fact]: Bob is white.
- triple8 [Fact]: Gary is furry.
- triple10 [Fact]: Gary is rough.
- triple11 [Fact]: Harry is big.
- triple12 [Fact]: Harry is furry.
- triple13 [Fact]: Harry is nice.
- triple14 [Fact]: Harry is quiet.
- triple15 [Fact]: Harry is rough.
- triple16 [Fact]: Harry is white.
**T3 关键证据**
- triple9 [Fact]: Gary is quiet.

完整材料参考答案：True

## proof · RelNoneg-OWA-D2-1890/Q6

The bald eagle is not rough.

**T1**
- rule1 [Rule]: If someone is red then they chase the bald eagle.
- rule2 [Rule]: If someone chases the bald eagle then the bald eagle is rough.
- triple1 [Fact]: The bald eagle chases the rabbit.
**T2 增量**
- triple3 [Fact]: The bald eagle sees the cat.
- triple4 [Fact]: The cat is young.
- triple5 [Fact]: The rabbit sees the cat.
- triple6 [Fact]: The rabbit sees the squirrel.
- triple7 [Fact]: The squirrel is young.
**T3 关键证据**
- triple2 [Fact]: The bald eagle is red.

完整材料参考答案：False

## proof · AttNoneg-OWA-D2-715/Q3

Erin is rough.

**T1**
- rule1 [Rule]: Round things are furry.
- rule2 [Rule]: Round things are nice.
- rule3 [Rule]: All smart things are rough.
- rule4 [Rule]: If something is smart then it is green.
- rule5 [Rule]: Nice things are quiet.
- rule6 [Rule]: If something is rough and smart then it is nice.
- triple1 [Fact]: Bob is round.
**T2 增量**
- triple2 [Fact]: Erin is quiet.
**T3 关键证据**
- triple3 [Fact]: Erin is smart.

完整材料参考答案：True

## proof · RelNoneg-OWA-D2-995/Q4

The lion does not need the cow.

**T1**
- rule1 [Rule]: If something visits the cow and it needs the cow then the cow is round.
- rule2 [Rule]: If something is rough and it visits the lion then the lion needs the cow.
- rule3 [Rule]: If something is rough then it needs the lion.
- triple1 [Fact]: The cow chases the lion.
**T2 增量**
- triple2 [Fact]: The cow is cold.
- triple3 [Fact]: The cow is red.
- triple5 [Fact]: The cow needs the lion.
- triple6 [Fact]: The cow visits the lion.
- triple7 [Fact]: The lion chases the cow.
- triple8 [Fact]: The lion is cold.
- triple9 [Fact]: The lion is red.
- triple10 [Fact]: The lion is round.
- triple11 [Fact]: The lion is young.
- triple12 [Fact]: The lion visits the cow.
**T3 关键证据**
- triple4 [Fact]: The cow is rough.

完整材料参考答案：False

## proof · RelNoneg-OWA-D2-1141/Q5

The mouse chases the mouse.

**T1**
- rule1 [Rule]: If someone is cold and they see the lion then the lion eats the mouse.
- rule2 [Rule]: If someone is nice then they eat the lion.
- rule3 [Rule]: If someone sees the mouse then the mouse is cold.
- rule4 [Rule]: If someone is nice and they see the mouse then they chase the mouse.
- rule5 [Rule]: If someone is green and cold then they see the mouse.
- rule6 [Rule]: If someone eats the mouse and they see the lion then they chase the mouse.
- triple1 [Fact]: The lion chases the mouse.
**T2 增量**
- triple2 [Fact]: The lion eats the mouse.
- triple3 [Fact]: The lion is cold.
- triple4 [Fact]: The lion is green.
- triple5 [Fact]: The lion is nice.
- triple6 [Fact]: The lion is red.
- triple7 [Fact]: The lion is rough.
- triple8 [Fact]: The lion sees the mouse.
- triple9 [Fact]: The mouse chases the lion.
- triple10 [Fact]: The mouse eats the lion.
- triple11 [Fact]: The mouse is cold.
- triple13 [Fact]: The mouse is nice.
- triple14 [Fact]: The mouse is red.
- triple15 [Fact]: The mouse is rough.
- triple16 [Fact]: The mouse sees the lion.
**T3 关键证据**
- triple12 [Fact]: The mouse is green.

完整材料参考答案：True

## proof · RelNoneg-OWA-D2-770/Q6

The tiger does not eat the cat.

**T1**
- rule1 [Rule]: If someone is rough and they see the lion then they eat the cat.
- rule2 [Rule]: If someone sees the tiger then they eat the lion.
- rule3 [Rule]: If someone eats the lion and they see the lion then they eat the cat.
- rule4 [Rule]: If the lion chases the cat and the cat eats the lion then the cat chases the bear.
- rule5 [Rule]: If someone eats the tiger then the tiger sees the lion.
- rule6 [Rule]: If the tiger sees the bear then the bear is rough.
- triple1 [Fact]: The bear sees the cat.
**T2 增量**
- triple3 [Fact]: The lion is red.
- triple4 [Fact]: The tiger is rough.
**T3 关键证据**
- triple2 [Fact]: The cat eats the tiger.

完整材料参考答案：False

## proof · AttNoneg-OWA-D2-1671/Q3

Fiona is green.

**T1**
- rule1 [Rule]: All nice people are cold.
- rule2 [Rule]: All nice, cold people are green.
- rule3 [Rule]: All smart people are blue.
- rule4 [Rule]: If someone is young then they are blue.
- rule5 [Rule]: Cold people are young.
- rule6 [Rule]: Round people are cold.
- triple1 [Fact]: Fiona is blue.
**T2 增量**
- triple2 [Fact]: Fiona is cold.
- triple4 [Fact]: Fiona is round.
- triple5 [Fact]: Fiona is smart.
- triple6 [Fact]: Fiona is young.
- triple7 [Fact]: Gary is blue.
- triple8 [Fact]: Gary is green.
- triple9 [Fact]: Gary is nice.
- triple10 [Fact]: Gary is round.
**T3 关键证据**
- triple3 [Fact]: Fiona is nice.

完整材料参考答案：True

## proof · AttNoneg-OWA-D2-2251/Q4

Dave is not young.

**T1**
- rule1 [Rule]: Kind people are young.
- rule2 [Rule]: Nice people are young.
- rule3 [Rule]: Big, kind people are young.
- rule4 [Rule]: If someone is young and big then they are furry.
- rule5 [Rule]: Nice, kind people are furry.
- rule6 [Rule]: Smart, young people are nice.
- rule7 [Rule]: Big, nice people are cold.
- rule8 [Rule]: If someone is big and furry then they are nice.
- triple1 [Fact]: Dave is cold.
**T2 增量**
- triple3 [Fact]: Fiona is big.
- triple4 [Fact]: Fiona is kind.
- triple5 [Fact]: Fiona is smart.
- triple6 [Fact]: Gary is cold.
- triple7 [Fact]: Gary is young.
**T3 关键证据**
- triple2 [Fact]: Dave is kind.

完整材料参考答案：False

## proof · RelNoneg-OWA-D2-380/Q5

The cat likes the mouse.

**T1**
- rule1 [Rule]: If someone needs the mouse then the mouse likes the tiger.
- rule2 [Rule]: If someone needs the cat then the cat likes the bald eagle.
- rule3 [Rule]: If someone is kind and they like the mouse then they are blue.
- rule4 [Rule]: If someone is young and they need the cat then the cat needs the tiger.
- rule5 [Rule]: If someone needs the mouse then they are kind.
- rule6 [Rule]: If someone needs the cat then they need the mouse.
- rule7 [Rule]: If someone is kind and they like the cat then the cat likes the mouse.
- rule8 [Rule]: If someone needs the mouse then they like the cat.
- triple1 [Fact]: The bald eagle is blue.
**T2 增量**
- triple3 [Fact]: The cat needs the tiger.
- triple4 [Fact]: The cat visits the mouse.
- triple5 [Fact]: The mouse is blue.
- triple6 [Fact]: The tiger is young.
- triple7 [Fact]: The tiger visits the bald eagle.
**T3 关键证据**
- triple2 [Fact]: The cat needs the mouse.

完整材料参考答案：True

## proof · AttNoneg-OWA-D2-1370/Q6

Gary is not round.

**T1**
- rule1 [Rule]: White things are rough.
- rule2 [Rule]: Furry, smart things are rough.
- rule3 [Rule]: If Gary is round and Gary is green then Gary is red.
- rule4 [Rule]: Round, green things are red.
- rule5 [Rule]: Green, smart things are furry.
- rule6 [Rule]: If something is rough and green then it is round.
- triple1 [Fact]: Bob is furry.
**T2 增量**
- triple2 [Fact]: Bob is green.
- triple3 [Fact]: Bob is red.
- triple4 [Fact]: Bob is rough.
- triple5 [Fact]: Bob is round.
- triple6 [Fact]: Bob is smart.
- triple7 [Fact]: Bob is white.
- triple8 [Fact]: Gary is furry.
- triple10 [Fact]: Gary is red.
- triple11 [Fact]: Gary is smart.
- triple12 [Fact]: Gary is white.
**T3 关键证据**
- triple9 [Fact]: Gary is green.

完整材料参考答案：False

## proof · AttNoneg-OWA-D2-1875/Q3

Harry is furry.

**T1**
- rule1 [Rule]: Cold, round people are nice.
- rule2 [Rule]: White, furry people are cold.
- rule3 [Rule]: Nice people are cold.
- rule4 [Rule]: If someone is round then they are furry.
- rule5 [Rule]: All cold, round people are white.
- rule6 [Rule]: All furry, cold people are green.
- rule7 [Rule]: Green people are furry.
- rule8 [Rule]: All furry, white people are cold.
- triple1 [Fact]: Erin is furry.
**T2 增量**
- triple2 [Fact]: Harry is cold.
**T3 关键证据**
- triple3 [Fact]: Harry is round.

完整材料参考答案：True

## proof · RelNoneg-OWA-D2-1748/Q4

The squirrel does not see the cow.

**T1**
- rule1 [Rule]: If someone eats the dog then they see the cow.
- rule2 [Rule]: If someone is red then they see the dog.
- rule3 [Rule]: If someone sees the cow then the cow is big.
- triple1 [Fact]: The bald eagle eats the dog.
**T2 增量**
- triple2 [Fact]: The bald eagle eats the squirrel.
- triple3 [Fact]: The bald eagle is big.
- triple4 [Fact]: The bald eagle sees the dog.
- triple5 [Fact]: The bald eagle visits the squirrel.
- triple6 [Fact]: The cow eats the bald eagle.
- triple7 [Fact]: The cow eats the squirrel.
- triple8 [Fact]: The cow visits the bald eagle.
- triple9 [Fact]: The cow visits the squirrel.
- triple10 [Fact]: The dog eats the cow.
- triple11 [Fact]: The dog is red.
- triple12 [Fact]: The dog visits the cow.
- triple14 [Fact]: The squirrel is blue.
- triple15 [Fact]: The squirrel is rough.
- triple16 [Fact]: The squirrel sees the bald eagle.
**T3 关键证据**
- triple13 [Fact]: The squirrel eats the dog.

完整材料参考答案：False

## proof · RelNoneg-OWA-D2-166/Q5

The cow needs the mouse.

**T1**
- rule1 [Rule]: If someone visits the tiger and the tiger needs the cow then the tiger visits the lion.
- rule2 [Rule]: If someone needs the mouse and the mouse is round then the mouse is young.
- rule3 [Rule]: If someone sees the mouse and they see the cow then they need the mouse.
- rule4 [Rule]: If someone visits the mouse and they are big then they visit the lion.
- rule5 [Rule]: If someone sees the cow and they are nice then the cow is young.
- rule6 [Rule]: If someone sees the mouse then they see the cow.
- triple2 [Fact]: The lion sees the mouse.
**T2 增量**
- triple3 [Fact]: The mouse needs the tiger.
- triple4 [Fact]: The tiger visits the mouse.
**T3 关键证据**
- triple1 [Fact]: The cow sees the mouse.

完整材料参考答案：True

## proof · AttNoneg-OWA-D2-2365/Q6

Gary is not big.

**T1**
- rule1 [Rule]: If Gary is green and Gary is nice then Gary is big.
- rule2 [Rule]: All blue things are nice.
- triple1 [Fact]: Fiona is blue.
**T2 增量**
- triple2 [Fact]: Fiona is cold.
- triple3 [Fact]: Fiona is quiet.
- triple5 [Fact]: Gary is cold.
- triple6 [Fact]: Gary is green.
- triple7 [Fact]: Gary is young.
**T3 关键证据**
- triple4 [Fact]: Gary is blue.

完整材料参考答案：False

## hotpot · 5abb326055429966062416e7

Ruddles Brewery is owned by a pub retailer and brewer based in what city?

**T1**
- page [Ruddles Brewery]: Ruddles Brewery
**T2 增量**
- bridge [Ruddles Brewery]: The brand is now owned by Greene King who still brew beers under the Ruddles name in Suffolk, although the current recipes are not those used at the original brewery.
**T3 关键证据**
- target [Greene King]: It is based in Bury St Edmunds, Suffolk, England.

完整材料参考答案：Bury St Edmunds

## hotpot · 5ae3b1ba5542992f92d82343

Which university did the third pick by the Philadelphia 76ers in the 2014 NBA draft attend before he was drafted?

**T1**
- page [2015–16 Philadelphia 76ers season]: 2015–16 Philadelphia 76ers season
**T2 增量**
- bridge [2015–16 Philadelphia 76ers season]: It was also the second straight season that Joel Embiid, their third pick in the 2014 NBA draft, would not suit up for the 76ers due to a leg injury.
**T3 关键证据**
- target [Joel Embiid]: After one year of college basketball at the University of Kansas, he was drafted with the third overall pick in the 2014 NBA draft by the 76ers.

完整材料参考答案：University of Kansas

## hotpot · 5ab953a45542996be202047f

When was the first stud book created for the breed of horse that came from Rotrou introducing Arabian horses to Perche?

**T1**
- page [Rotrou III, Count of Perche]: Rotrou III, Count of Perche
**T2 增量**
- bridge [Rotrou III, Count of Perche]: He is commonly credited with introducing Arabian horses to the Perche, giving rise to the Percheron breed.
**T3 关键证据**
- target [Percheron]: Exports of Percherons from France to the United States and other countries rose exponentially in the late 19th century, and the first purely Percheron stud book was created in France in 1883.

完整材料参考答案：1883

## hotpot · 5a7f0c4b5542993067513600

WHICH GROUP OF PEOPLE NICKNAMED THE US ARMYS REGIMENT "BUFFALO SOLDIERS" IN WHICH THOMAS SHAW WON THE MEDAL OF HONOR DURING THE INDIAN WARS?

**T1**
- page [Thomas Shaw (Medal of Honor)]: Thomas Shaw (Medal of Honor)
**T2 增量**
- bridge [Thomas Shaw (Medal of Honor)]: Thomas Shaw (1846 – June 23, 1895) was a Buffalo Soldier in the United States Army and a recipient of America's highest military decoration – the Medal of Honor – for his actions in the Indian Wars of the western United States.
**T3 关键证据**
- target [Buffalo Soldier]: This nickname was given to the "Negro Cavalry" by the Native American tribes they fought in the Indian Wars.

完整材料参考答案：Native American tribes

## hotpot · 5a8d42c95542994ba4e3dc43

Dr. Saleha Mahmood Abedin's daughter was born in what year ?

**T1**
- page [Institute of Muslim Minority Affairs]: Institute of Muslim Minority Affairs
**T2 增量**
- bridge [Institute of Muslim Minority Affairs]: Pakistani-born Dr. Saleha Mahmood Abedin, the mother of Hillary Clinton aide Huma Abedin, is Director of the Institute.
**T3 关键证据**
- target [Huma Abedin]: Huma Mahmood Abedin (born July 28, 1976) is an American political staffer who was vice chair of Hillary Clinton's 2016 campaign for President of the United States.

完整材料参考答案：1976

## hotpot · 5ae7edee554299540e5a56ad

The Church of the Guanche People was founded in the city that is on the most populated island of what larger area?

**T1**
- page [Church of the Guanche People]: Church of the Guanche People
**T2 增量**
- bridge [Church of the Guanche People]: The Church of the Guanche People (Spanish: "Iglesia del Pueblo Guanche" ) is a religious organisation, founded in 2001 in the city of San Cristóbal de La Laguna (Tenerife, Canary Islands, Spain).
**T3 关键证据**
- target [Tenerife]: Tenerife is the largest and most populous island of Macaronesia.

完整材料参考答案：Macaronesia

## hotpot · 5ae0198455429942ec259c1e

How many times did the man who coached the 1986-87 UNLV Runnin' Rebels fail to win 20 games in a season?

**T1**
- page [1986–87 UNLV Runnin' Rebels basketball team]: 1986–87 UNLV Runnin' Rebels basketball team
**T2 增量**
- bridge [1986–87 UNLV Runnin' Rebels basketball team]: The 1986–87 UNLV Runnin' Rebels basketball team represented the University of Nevada Las Vegas in NCAA Division I men's competition in the 1986–87 season under head coach Jerry Tarkanian.
**T3 关键证据**
- target [Jerry Tarkanian]: Overall, he won over 700 games in his career, and only twice failed to win 20 games in a season.

完整材料参考答案：twice

## hotpot · 5abbeb7d554299114383a09b

Pulsed Pressure Cavitation Technique was developed at a natioal laboratory sponsored by what U.S. department?

**T1**
- page [Pulsed Pressure Cavitation Technique]: Pulsed Pressure Cavitation Technique
**T2 增量**
- bridge [Pulsed Pressure Cavitation Technique]: It is developed at Oak Ridge National Laboratory.
**T3 关键证据**
- target [Oak Ridge National Laboratory]: Oak Ridge National Laboratory (ORNL) is an American multiprogram science and technology national laboratory sponsored by the U.S. Department of Energy (DOE) and administered, managed, and operated by UT-Battelle as a federally funded research and development center (FFRDC) under a contract with the DOE.

完整材料参考答案：U.S. Department of Energy

## hotpot · 5a732aa055429901807daf9f

What year did the largest convention center in the U.S. state of Georgia open?

**T1**
- page [Georgia International Convention Center]: Georgia International Convention Center
**T2 增量**
- bridge [Georgia International Convention Center]: The Georgia International Convention Center or GICC, opened in April 2009, is the second largest convention center in the U.S. state of Georgia, second only to the Georgia World Congress Center.
**T3 关键证据**
- target [Georgia World Congress Center]: Opened in 1976, the GWCC was the first state-owned convention center established in the United States.

完整材料参考答案：1976

## hotpot · 5a81ed345542995ce29dcc85

The Florida Atlantic Owls team represents a school classified by the Carnegie Foundation as what?

**T1**
- page [Florida Atlantic Owls women's basketball]: Florida Atlantic Owls women's basketball
**T2 增量**
- bridge [Florida Atlantic Owls women's basketball]: The Florida Atlantic Owls women's basketball team represents Florida Atlantic University in women's basketball.
**T3 关键证据**
- target [Florida Atlantic University]: Florida Atlantic University is classified by the Carnegie Foundation as a research university with high research activity.

完整材料参考答案：a research university

## hotpot · 5a882d9a5542997e5c09a599

I Love Melvin is a musical and dancing comedy film starring an American dancer, singer, and actor who co=starred with a talking mule named what? 

**T1**
- page [I Love Melvin]: I Love Melvin
**T2 增量**
- bridge [I Love Melvin]: I Love Melvin is a 1953 American Technicolor MGM musical and dancing comedy film directed by Don Weis starring Donald O'Connor and Debbie Reynolds.
**T3 关键证据**
- target [Donald O'Connor]: Donald David Dixon Ronald O’Connor (August 28, 1925 – September 27, 2003) was an American dancer, singer, and actor who came to fame in a series of movies in which he co-starred alternately with Gloria Jean, Peggy Ryan, and Francis the Talking Mule.

完整材料参考答案：Francis

## hotpot · 5a808f96554299485f598655

Vasily Agapkin's most well-known march was written in honor of what event?

**T1**
- page [Vasily Agapkin]: Vasily Agapkin
**T2 增量**
- bridge [Vasily Agapkin]: Vasily Ivanovich Agapkin (Russian: Васи́лий Ива́нович Ага́пкин ; 3 February 1884 – 29 October 1964) was a Soviet military orchestra conductor, composer, and author of the well-known march "Farewell of Slavianka" (written 1912).
**T3 关键证据**
- target [Farewell of Slavianka]: Farewell of Slavianka (Russian: Прощание славянки - "Proshchaniye slavyanki") is a Russian patriotic march, written by the composer Vasily Agapkin in honour of the Slavic women accompanying their husbands in the First Balkan War.

完整材料参考答案：the Slavic women accompanying their husbands in the First Balkan War.

## hotpot · 5abe4a365542993f32c2a0dc

Rosi Golan's songs were featured in commercials for a brand of Artsana, that's been working for over 50 years, and is present in how many countries?

**T1**
- page [Rosi Golan]: Rosi Golan
**T2 增量**
- bridge [Rosi Golan]: Her songs have been featured in feature films such as "Dear John" and "Tiger Eyes", various TV shows such as "Vampire Diaries", "Grey's Anatomy", "Private Practice", "Brothers & Sisters", "One Tree Hill", "Ghost Whisperer", and numerous commercials for companies such as Chicco, Pantene, J. C. Penney and Walmart.
**T3 关键证据**
- target [Chicco]: Chicco (] ) is a brand of Artsana, that's been working for over 50 years in the field of children's products, and is now present in more than 120 countries worldwide.

完整材料参考答案：more than 120 countries

## hotpot · 5ade99235542997c77adee7f

Where is the headquarter of the American multinational chemical corporation who's part is Dow AgroSciences?

**T1**
- page [Enlist Weed Control System]: Enlist Weed Control System
**T2 增量**
- bridge [Enlist Weed Control System]: The system was developed by Dow AgroSciences, part of Dow Chemical Company.
**T3 关键证据**
- target [Dow Chemical Company]: The Dow Chemical Company, commonly referred to as Dow, was an American multinational chemical corporation headquartered in Midland, Michigan, United States, and the predecessor of the merged company DowDuPont.

完整材料参考答案：Midland, Michigan, United States

## hotpot · 5abc8d00554299700f9d78fd

Matthew Butturini was born in a town on the Tweed River how many km north-east of Sydney?

**T1**
- page [Matthew Butturini]: Matthew Butturini
**T2 增量**
- bridge [Matthew Butturini]: Matthew Butturini (born 7 August 1987 in Murwillumbah) is an Australian field hockey player.
**T3 关键证据**
- target [Murwillumbah]: Murwillumbah is a town in far north-eastern New South Wales, Australia, in the Tweed Shire, on the Tweed River, 848 km north-east of Sydney, 13 km south of the Queensland border and 132 km south of Brisbane.

完整材料参考答案：848

## hotpot · 5a7cef5d55429909bec768ac

The was the album with the song  Unbelievable by American rapper The Notorious B.I.G released?

**T1**
- page [Unbelievable (The Notorious B.I.G. song)]: Unbelievable (The Notorious B.I.G. song)
**T2 增量**
- bridge [Unbelievable (The Notorious B.I.G. song)]: Unbelievable is a song by American rapper The Notorious B.I.G., recorded for his debut studio album Ready to Die.
**T3 关键证据**
- target [Ready to Die]: Ready to Die is the debut studio album by American rapper The Notorious B.I.G.; it was released on September 13, 1994, by Bad Boy Records and Arista Records.

完整材料参考答案：September 13, 1994

## hotpot · 5ab6aa4c55429953192ad359

In the NASA mission where Moon trees were taken into space, what was the nickname of the Command Module?

**T1**
- page [Moon tree]: Moon tree
**T2 增量**
- bridge [Moon tree]: Moon trees are trees grown from 500 seeds taken into orbit around the Moon by Stuart Roosa during the Apollo 14 mission in 1971.
**T3 关键证据**
- target [Stuart Roosa]: While Shepard and Mitchell spent two days on the lunar surface, Roosa conducted experiments from orbit in the Command Module "Kitty Hawk".

完整材料参考答案："Kitty Hawk"

## hotpot · 5a847e805542993344746140

Margaret Clifford, Countess of Derby was the daughter the Earl who was seated at which castle from 1310 to 1676?

**T1**
- page [Margaret Clifford, Countess of Derby]: Margaret Clifford, Countess of Derby
**T2 增量**
- bridge [Margaret Clifford, Countess of Derby]: Margaret Stanley, Countess of Derby (née Lady Margaret Clifford; 1540 – 28 September 1596) was the only surviving daughter of Henry Clifford, 2nd Earl of Cumberland and Lady Eleanor Brandon.
**T3 关键证据**
- target [Henry Clifford, 2nd Earl of Cumberland]: Henry Clifford, 2nd Earl of Cumberland (1517 – January 1570) was a member of the Clifford family, seated at Skipton Castle from 1310 to 1676.

完整材料参考答案：Skipton Castle

## hotpot · 5a8d0c1b5542994ba4e3dbb3

In which language is the notable song by Suresh Peters from "Gentleman "?

**T1**
- page [Suresh Peters]: Suresh Peters
**T2 增量**
- bridge [Suresh Peters]: Suresh Peters is a music director and playback rapper/singer for films in India whose notable songs include "Chikku Bukku Rayile" from "Gentleman "and "Style" from the film "".
**T3 关键证据**
- target [Chikku Bukku Rayile]: "Chikku Bukku Rayile" is a song, sung in Tamil, featured in the 1993 Tamil film "Gentleman".

完整材料参考答案：Tamil

## hotpot · 5a7265815542990c210a411b

What is the call sign of the airline that operates the flight with United Express Flight 3411 incident?

**T1**
- page [United Express Flight 3411 incident]: United Express Flight 3411 incident
**T2 增量**
- bridge [United Express Flight 3411 incident]: Republic Airline operated the scheduled passenger flight on behalf of United Express, a United Airlines regional branch.
**T3 关键证据**
- target [Republic Airline]: Its call sign "Brickyard" is derived from the nickname of the Indianapolis Motor Speedway.

完整材料参考答案：Brickyard

## hotpot · 5ae3eabc5542995dadf2424f

Thea Ruth White is best known for her voice over work as Muriel Bagge on  an American animated horror comedy television series created for who?

**T1**
- page [Thea White]: Thea White
**T2 增量**
- bridge [Thea White]: Thea Ruth White (née Zitzner; born 1940) is an American voice actress best known for her voice over work as Muriel Bagge on "Courage the Cowardly Dog".
**T3 关键证据**
- target [Courage the Cowardly Dog]: Courage the Cowardly Dog is an American animated horror comedy television series created by John R. Dilworth for Cartoon Network as part of the network's Cartoon Cartoons block.

完整材料参考答案：Cartoon Network

## hotpot · 5ab84bf555429916710eb01f

In 1991 Euromarché was bought by a chain that operated how any hypermarkets at the end of 2016?

**T1**
- page [Euromarché]: Euromarché
**T2 增量**
- bridge [Euromarché]: In June 1991, the group was rebought by its rival, Carrefour, for 5,2 billion francs.
**T3 关键证据**
- target [Carrefour]: It is one of the largest hypermarket chains in the world (with 1,462 hypermarkets at the end of 2016).

完整材料参考答案：1,462

## hotpot · 5abea7c25542990832d3a068

The State Theatre is part of a performing arts centre located in what Australian suburb?

**T1**
- page [State Theatre (Melbourne)]: State Theatre (Melbourne)
**T2 增量**
- bridge [State Theatre (Melbourne)]: The State Theatre opened in 1984 and is part of the Arts Centre Melbourne located by the Yarra River and St Kilda Road.
**T3 关键证据**
- target [Arts Centre Melbourne]: The Arts Centre Melbourne, originally known as the Victorian Arts Centre and briefly officially called the Arts Centre, is a performing arts centre consisting of a complex of theatres and concert halls in the Melbourne Arts Precinct, located in the central Melbourne suburb of Southbank in Victoria, Australia.

完整材料参考答案：Southbank

## hotpot · 5ac43530554299204fd21f0a

Annette Crosbie was nominated for the BAFTA Award for Best Actress in a Supporting Role for a 1976 film that is a retelling of what classic fairy tale?

**T1**
- page [Annette Crosbie]: Annette Crosbie
**T2 增量**
- bridge [Annette Crosbie]: She twice won the BAFTA TV Award for Best Actress, for "The Six Wives of Henry VIII" in 1971 and "Edward the Seventh" in 1976, and was nominated for the BAFTA Award for Best Actress in a Supporting Role for the 1976 film "The Slipper and the Rose".
**T3 关键证据**
- target [The Slipper and the Rose]: The Slipper and the Rose is a 1976 British musical film retelling the classic fairy tale of Cinderella.

完整材料参考答案：Cinderella

## iirc · q_11403

How many novels make up the historical novels series written by George MacDonald Fraser?

**T1**
- page [Tom Brown's School Days]: Tom Brown's School Days
**T2 增量**
- main0 [Tom Brown's School Days]: The character of Flashman was adapted by the British writer George MacDonald Fraser as the adult narrator and hero (or anti-hero) of his popular series of "Flashman" historical novels called The Flashman Papers.
**T3 关键证据**
- link [The Flashman Papers]: Fraser went on to write a total of eleven novels and one collection of short stories featuring the character

完整材料参考答案：eleven

## iirc · q_11563

What position did the player traded to the Bucs play?

**T1**
- page [2004 Dallas Cowboys season]: 2004 Dallas Cowboys season
**T2 增量**
- main0 [2004 Dallas Cowboys season]: In return for Johnson, the Buccaneers received Joey Galloway.
**T3 关键证据**
- link [Joey Galloway]: Joseph Scott Galloway (born November 20, 1971) is a former American football wide receiver 

完整材料参考答案：wide receiver

## iirc · q_11950

How well did Central FC do in the 2015-16 season?

**T1**
- page [Rundell Winchester]: Rundell Winchester
**T2 增量**
- main0 [Rundell Winchester]: Following the season, Winchester signed a two-year contract extension, keeping him with Central FC until the end of the 2015–16 seaso
**T3 关键证据**
- link [2015–16 TT Pro League]: The season began on 25 September 2015 and concluded on 21 May 2016 with the crowning of Central FC as the league champion.

完整材料参考答案：league champion

## iirc · q_11311

What is the population of the place in the Cape Colony that Depelchin sailed for in 1879?

**T1**
- page [Henri Depelchin]: Henri Depelchin
**T2 增量**
- main0 [Henri Depelchin]: In 1879, Depelchin sailed for Cape Town in the Cape Colony
**T3 关键证据**
- link [Cape Town]: According to the South African National Census of 2011, the population of the City of Cape Town metropolitan municipalityan area that includes suburbs and exurbs not always considered as part of Cape Townis 3,740,026 people.

完整材料参考答案：3,740,026

## iirc · q_11061

When did BCCL start as a business?

**T1**
- page [Phulwartanr]: Phulwartanr
**T2 增量**
- main0 [Phulwartanr]: Most of the DMC area is shown in the maps for the central and southern portions of the district. Three operational areas of BCCL operate fully within the region
**T3 关键证据**
- link [Bharat Coking Coal]:  It was incorporated in January, 1972

完整材料参考答案：January, 1972

## iirc · q_11325

Who controlled Libya before Italy?

**T1**
- page [Victor Emmanuel III of Italy]: Victor Emmanuel III of Italy
**T2 增量**
- main0 [Victor Emmanuel III of Italy]: Grandi told Ciano that the king must be either "crazy" and/or "senile" as he was utterly passive, refusing to act against Mussolini. In late 1942, Italian Libya was lost.
**T3 关键证据**
- link [Italian Libya]: Italian Libya (; , ) was a colony of the Kingdom of Italy located in North Africa, in what is now modern Libya. Italian Libya was formed from the Italian colonies of Cyrenaica and Tripolitania that were taken by the Kingdom of Italy from the Ottoman Empire in 1911

完整材料参考答案：Ottoman Empire

## iirc · q_11020

In what year was the Foreign Agents Registration Act created?

**T1**
- page [Dennis Hastert]: Dennis Hastert
**T2 增量**
- main0 [Dennis Hastert]: According to Foreign Agents Registration Act filings
**T3 关键证据**
- link [Foreign Agents Registration Act]: The Foreign Agents Registration Act (FARA) is a United States law passed in 1938

完整材料参考答案：1938

## iirc · q_11913

Who was the head coach for the Philadelphia Flyers when Lindros arrived on a trade?

**T1**
- page [Colorado Avalanche]: Colorado Avalanche
**T2 增量**
- main0 [Colorado Avalanche]: On June 30, 1992, he was traded to the Philadelphia Flyers in exchange for five players
- main2 [Colorado Avalanche]:  On June 30, 1992, he was traded to the Philadelphia Flyers in exchange for five players,
**T3 关键证据**
- link [Philadelphia Flyers]: In 1992–93, Recchi set the franchise record for points in a season with 123 (53 goals and 70 assists) and Lindros scored 41 goals in 61 games. After struggling early, the Flyers made a run at the playoffs, but came four points short of the last spot. Head coach Bill Dineen was fired at the season's end

完整材料参考答案：Bill Dineen

## iirc · q_11977

Which side was victorious in the war after which Guillén and his family were forced into exile in the USA?

**T1**
- page [Claudio Guillén]: Claudio Guillén
**T2 增量**
- main0 [Claudio Guillén]: At the age of fifteen, after the Spanish Civil War, he and his family were forced into exile in the USA.
**T3 关键证据**
- link [Spanish Civil War]: The Nationalists won the war, 

完整材料参考答案：The Nationalists

## iirc · q_11239

When was the school where Zenoni studied under  Carlo Boniforti founded?

**T1**
- page [Margherita Zenoni]: Margherita Zenoni
**T2 增量**
- main0 [Margherita Zenoni]: went on to further training with Carlo Boniforti at the Milan Conservatory.
**T3 关键证据**
- link [Milan Conservatory]: The conservatory was established by a royal decree of 1807

完整材料参考答案：1807

## iirc · q_11715

What is the capacity of the stadium that the 2008 all-stars futures game took place in?

**T1**
- page [Shairon Martis]: Shairon Martis
**T2 增量**
- main0 [Shairon Martis]: the 2008 All-Star Futures Game in Yankee Stadium.
**T3 关键证据**
- link [Yankee Stadium]: 50,287 fans can be seated, with a standing room capacity of 52,325.

完整材料参考答案：50,287 fans can be seated, with a standing room capacity of 52,325

## iirc · q_11798

What college team did the rookie punter play for who attempted a surprise onside kick on the opening play of the game helping the Bills recover?

**T1**
- page [2001 Buffalo Bills season]: 2001 Buffalo Bills season
**T2 增量**
- main0 [2001 Buffalo Bills season]: Rookie punter Brian Moorman attempted a surprise onside kick on the opening play of the game, and the Bills recovered
**T3 关键证据**
- link [Brian Moorman]: Brian Donald Moorman (born February 5, 1976) is a former American football punter. He played college football for Pittsburg State University

完整材料参考答案：Pittsburg State University

## iirc · q_11835

How many people live in the city that Zlatko was born in?

**T1**
- page [Zlatko Baloković]: Zlatko Baloković
**T2 增量**
- main0 [Zlatko Baloković]: He was born in Zagreb, Croatia (at the time part of Austria-Hungary),
**T3 关键证据**
- link [Zagreb]: The estimated population of the city in 2018 was 820,678.

完整材料参考答案：820,678

## iirc · q_11255

What country was Mindaugas imprisoned in until 1956 before returning to Lithuania?

**T1**
- page [Mindaugas Šliūpas]: Mindaugas Šliūpas
**T2 增量**
- main0 [Mindaugas Šliūpas]: Šliūpas was arrested on 16 June 1945 and was imprisoned in a Dalstroy camp in the Magadan Oblast. He was released in 1956 and returned to Lithuania
**T3 关键证据**
- link [Magadan Oblast]: Magadan Oblast () is a federal subject (an oblast) of Russia

完整材料参考答案：Russia

## iirc · q_11176

What is the real name of the wrestler that Finn Balor challenged for the NWA World Historic Middleweight title after a six-man tag team match?

**T1**
- page [Finn Bálor]: Finn Bálor
**T2 增量**
- main0 [Finn Bálor]: After pinning Volador Jr. for the win, Devitt challenged him to a match for the NWA World Historic Middleweight Championship.
- main1 [Finn Bálor]: After pinning Volador Jr. for the win, Devitt challenged him to a match for the NWA World Historic Middleweight Championship. 
**T3 关键证据**
- link [Volador Jr.]: Ramón Ibarra Rivera (born January 26, 1981) is a Mexican luchador, or professional wrestler, best known for his work under the ring name Volador Jr. 

完整材料参考答案：Ramón Ibarra Rivera

## iirc · q_10907

What year was the Flying Corps founded?

**T1**
- page [Thomas Orde-Lees]: Thomas Orde-Lees
**T2 增量**
- main0 [Thomas Orde-Lees]: , Orde-Lees, with the assistance of Shackleton, secured a place in the Royal Flying Corps on 1 August 1917
**T3 关键证据**
- link [Royal Flying Corps]: The recommendations of the committee were accepted and on 13 April 1912 King George V signed a royal warrant establishing the Royal Flying Corps

完整材料参考答案：1912

## iirc · q_10839

In what country did Bain attend doctoral seminars of Wlad Godzich?

**T1**
- page [Thomas Bain (Orange)]: Thomas Bain (Orange)
**T2 增量**
- main0 [Thomas Bain (Orange)]: and later attended the doctoral seminars of Wlad Godzich in the University of Geneva.
- main1 [Thomas Bain (Orange)]: He completed M. Phil at the Geneva-based IUEE (Institute for European Studies), and later attended the doctoral seminars of Wlad Godzich in the University of Geneva.
**T3 关键证据**
- link [University of Geneva]: The University of Geneva (French: Université de Genève) is a public research university located in Geneva, Switzerland.

完整材料参考答案：Switzerland

## iirc · q_10866

On what day in 1779 did the Battle of Paulus Hook take place?

**T1**
- page [Hudson County, New Jersey]: Hudson County, New Jersey
**T2 增量**
- main0 [Hudson County, New Jersey]: The Battle of Paulus Hook, a surprise raid on a British fortification in 1779,
**T3 关键证据**
- link [Battle of Paulus Hook]: The Battle of Paulus Hook was fought on August 19, 1779

完整材料参考答案：August 19

## iirc · q_10859

Who was Chris Robinson's spouse when Rob Barraco joined New Earth Mud?

**T1**
- page [Rob Barraco]: Rob Barraco
**T2 增量**
- main0 [Rob Barraco]: In 2004, he joined Chris Robinson's New Earth Mud.
- main1 [Rob Barraco]: In 2004, he joined Chris Robinson's New Earth Mud.
**T3 关键证据**
- link [Chris Robinson (singer)]: In December 2000, Robinson married actress Kate Hudson. Their son was born in January 2004. On August 14, 2006, after nearly six years of marriage, Hudson's publicist announced their separation.

完整材料参考答案：Kate Hudson

## iirc · q_10881

Which country hosted the Olympics in 1988 where short track speed skating events were held as a demonstration sport?

**T1**
- page [List of Olympic medalists in short track speed skating]: List of Olympic medalists in short track speed skating
**T2 增量**
- main0 [List of Olympic medalists in short track speed skating]: short track speed skating events were held at the 1988 Winter Olympics as a demonstration sport
**T3 关键证据**
- link [1988 Winter Olympics]: The 1988 Winter Olympics, officially known as the XV Olympic Winter Games (), was a multi-sport event celebrated in and around Calgary, Alberta, Canada,

完整材料参考答案：Canada

## iirc · q_11133

What is the date of World Freedom Day?

**T1**
- page [Fang Chih]: Fang Chih
**T2 增量**
- main0 [Fang Chih]: The day of the prisoners return to Taiwan is now recognized as World Freedom Day in Taiwan and South Korea.
- main1 [Fang Chih]: The day of the prisoners return to Taiwan is now recognized as World Freedom Day in Taiwan and South Korea.
**T3 关键证据**
- link [World League for Freedom and Democracy]: World Freedom Day (, ) is a memorial day celebrated on 23 January in Taiwan and South Korea. 

完整材料参考答案：23 January

## iirc · q_11681

What month and day did the 1804 duel take place?

**T1**
- page [Weehawken Terminal]: Weehawken Terminal
**T2 增量**
- main0 [Weehawken Terminal]: Many duels, including the famous 1804 the Burr–Hamilton duel took place on a site latter obliterated by rail infrastructure.
**T3 关键证据**
- link [Burr–Hamilton duel]: The Burr–Hamilton duel was a duel fought at Weehawken, New Jersey between Vice President Aaron Burr and Alexander Hamilton, the former Secretary of the Treasury. It occurred on July 11, 1804,

完整材料参考答案：July 11

## iirc · q_10886

In what country did the first full staging in 2010 take place?

**T1**
- page [The Passenger (opera)]: The Passenger (opera)
**T2 增量**
- main0 [The Passenger (opera)]: The first full staging took place in 2010 at the Bregenzer Festspiele,
**T3 关键证据**
- link [Bregenzer Festspiele]: Bregenzer Festspiele (; Bregenz Festival) is a performing arts festival which is held every July and August in Bregenz in Vorarlberg (Austria).

完整材料参考答案：Austria

## iirc · q_11151

What state was Bascom from?

**T1**
- page [Battle of Fort Buchanan]: Battle of Fort Buchanan
**T2 增量**
- main0 [Battle of Fort Buchanan]: After Lieutenant George Bascom's 1860 confrontation with Chief Cochise sometimes called the Bascom Affair,
**T3 关键证据**
- link [George Nicholas Bascom]: George N. Bascom was born in Owingsville in Bath County, Kentucky.

完整材料参考答案：Kentucky

## vit · 5eb9573bc9e77c0008fa1981_4

47 meters down grossed over $ 37.5 million .

**T1**
- page [Topic]: 47 Meters Down-COLON- Uncaged
**T2 增量**
- excerpt [Partial target excerpt]: It received mixed reviews from critics and grossed $
**T3 关键证据**
- target [Target snapshot: 47 Meters Down-COLON- Uncaged]: It received mixed reviews from critics and grossed $ 38 million .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb9573bc9e77c0008fa1981_3（REFUTES）
It received mixed reviews from critics and grossed $ 37 million .

## vit · 5eb29889c9e77c0008d94379_1

The dark chocolate Bounty bar is sold in an orange wrapper .

**T1**
- page [Topic]: Bounty -LRB-chocolate bar-RRB-
**T2 增量**
- excerpt [Partial target excerpt]: Bounty has a coconut filling enrobed with milk chocolate ( which is sold in a blue wrapper ) or dark chocolate ( which is sold in a
**T3 关键证据**
- target [Target snapshot: Bounty -LRB-chocolate bar-RRB-]: Bounty has a coconut filling enrobed with milk chocolate ( which is sold in a blue wrapper ) or dark chocolate ( which is sold in a orange wrapper ) and is usually sold as two bars wrapped in one package .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb29889c9e77c0008d94379_2（REFUTES）
Bounty has a coconut filling enrobed with milk chocolate ( which is sold in a blue wrapper ) or dark chocolate ( which is sold in a red wrapper ) and is usually sold as two bars wrapped in one package .

## vit · 5eb29885c9e77c0008d926f9_4

The House ( film ) has more than 55 reviews , and an approval rating above 19 % on Rotten Tomatoes .

**T1**
- page [Topic]: The House -LRB-2017 film-RRB-
**T2 增量**
- excerpt [Partial target excerpt]: On review aggregator Rotten Tomatoes , the film has an approval rating of
**T3 关键证据**
- target [Target snapshot: The House -LRB-2017 film-RRB-]: On review aggregator Rotten Tomatoes , the film has an approval rating of 20 % based on 60 reviews , with an average rating of 3.5/10 .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb29885c9e77c0008d926f9_3（REFUTES）
On review aggregator Rotten Tomatoes , the film has an approval rating of 19 % based on 53 reviews , with an average rating of 3.5/10 .

## vit · 5ebbf32bc9e77c000929513b_2

Dean Lewis was born before 1985 .

**T1**
- page [Topic]: Dean Lewis
**T2 增量**
- excerpt [Partial target excerpt]: ) is a singer and songwriter from Australia .
**T3 关键证据**
- target [Target snapshot: Dean Lewis]: Dean Lewis ( born 21 October 1987 ) is a singer and songwriter from Australia .

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5ebbf32bc9e77c000929513b_1（SUPPORTS）
Dean Lewis ( born 21 October 1984 ) is a singer and songwriter from Australia .

## vit · 5ebbf32bc9e77c000929523d_2

Love , Simon earned under $ 17.4 million outside North America .

**T1**
- page [Topic]: Love, Simon
**T2 增量**
- excerpt [Partial target excerpt]: million , against a production budget of $ 17 million , ranking # 14 out of all films since 1980 in
**T3 关键证据**
- target [Target snapshot: Love, Simon]: , Love , Simon has grossed $ 40.8 million in the United States and Canada , and $ 17.5 million in other territories , for a worldwide total of $ 58.3 million , against a production budget of $ 17 million , ranking # 14 out of all films since 1980 in

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5ebbf32bc9e77c000929523d_1（SUPPORTS）
, Love , Simon has grossed $ 40.8 million in the United States and Canada , and $ 17.3 million in other territories , for a worldwide total of $ 58.1 million , against a production budget of $ 17 million , ranking # 14 out of all films since 1980 in

## vit · 5eb29889c9e77c0008d943c5_1

Aliko Dangote donated US $ 0.25 Million to the National Mosque .

**T1**
- page [Topic]: Aliko Dangote
**T2 增量**
- excerpt [Partial target excerpt]: Million ) to the National Mosque under the aegis of `` '' Friends of Obasanjo and Atiku '' '' . ''
**T3 关键证据**
- target [Target snapshot: Aliko Dangote]: `` He contributed N50 million ( US $ 0.25 Million ) to the National Mosque under the aegis of `` '' Friends of Obasanjo and Atiku '' '' . ''

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb29889c9e77c0008d943c5_2（REFUTES）
`` He contributed N50 million ( US $ 0.5 Million ) to the National Mosque under the aegis of `` '' Friends of Obasanjo and Atiku '' '' . ''

## vit · 5eb2988ac9e77c0008d945f0_1

Kesari grossed less than 181 crore domestically .

**T1**
- page [Topic]: Kesari -LRB-film-RRB-
**T2 增量**
- excerpt [Partial target excerpt]: crore and overseas gross 22.52 crore .
**T3 关键证据**
- target [Target snapshot: Kesari -LRB-film-RRB-]: Its domestic gross was 180.02 crore and overseas gross 22.52 crore .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb2988ac9e77c0008d945f0_2（REFUTES）
Its domestic gross was 182.28 crore and overseas gross 22.52 crore .

## vit · 5eb29888c9e77c0008d93301_3

Rohit Shetty was born before 1970 .

**T1**
- page [Topic]: Rohit Shetty
**T2 增量**
- excerpt [Partial target excerpt]: ) is an Indian film director and producer .
**T3 关键证据**
- target [Target snapshot: Rohit Shetty]: Rohit Shetty ( born 14 March 1973 ) is an Indian film director and producer .

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eb29888c9e77c0008d93301_4（SUPPORTS）
Rohit Shetty ( born 14 March 1963 ) is an Indian film director and producer .

## vit · 5eb9573bc9e77c0008fa1860_3

Little Monsters scored less than 86 % based on more than 70 reviews .

**T1**
- page [Topic]: Little Monsters -LRB-2019 film-RRB-
**T2 增量**
- excerpt [Partial target excerpt]: The review aggregator website Rotten Tomatoes reports an approval rating of
**T3 关键证据**
- target [Target snapshot: Little Monsters -LRB-2019 film-RRB-]: The review aggregator website Rotten Tomatoes reports an approval rating of 87 % with an average score of 6.89/10 , based on 67 reviews .

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eb9573bc9e77c0008fa1860_4（SUPPORTS）
The review aggregator website Rotten Tomatoes reports an approval rating of 84 % with an average score of 6.87/10 , based on 77 reviews .

## vit · 5eb29887c9e77c0008d92d95_3

Based on 56 reviews , Bright scored 30 % .

**T1**
- page [Topic]: Bright -LRB-film-RRB-
**T2 增量**
- excerpt [Partial target excerpt]: On review aggregator Rotten Tomatoes , the film has an approval rating of 30 % based on
**T3 关键证据**
- target [Target snapshot: Bright -LRB-film-RRB-]: On review aggregator Rotten Tomatoes , the film has an approval rating of 30 % based on 55 reviews , with an average rating of 3.9/10 .

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eb29887c9e77c0008d92d95_4（SUPPORTS）
On review aggregator Rotten Tomatoes , the film has an approval rating of 30 % based on 56 reviews , with an average rating of 3.9/10 .

## vit · 5eb29883c9e77c0008d92392_4

Wakefield had a population of under 80,000 in 2001 .

**T1**
- page [Topic]: Wakefield
**T2 增量**
- excerpt [Partial target excerpt]: Wakefield is a city in West Yorkshire , England , on the River Calder and the eastern edge of the Pennines , which had a population of
**T3 关键证据**
- target [Target snapshot: Wakefield]: Wakefield is a city in West Yorkshire , England , on the River Calder and the eastern edge of the Pennines , which had a population of 76,886 in 2001 , Office for National Statistics : Census 2001 : Urban Areas : Table KS01 : Usual Resident Population Retrieved 26 August 2009 increasing slightly for the five Wakefield wards ( East , North , Rural , South and West ) to 77,512 at the 2011 census .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb29883c9e77c0008d92392_3（REFUTES）
Wakefield is a city in West Yorkshire , England , on the River Calder and the eastern edge of the Pennines , which had a population of 99,251 at the 2011 Census .

## vit · 5eb29884c9e77c0008d924bd_1

Sistar 's split was announced on May 22 .

**T1**
- page [Topic]: Sistar
**T2 增量**
- excerpt [Partial target excerpt]: , 2017 , it was announced by Starship that Sistar would be reportedly disbanding after 7 years.
**T3 关键证据**
- target [Target snapshot: Sistar]: On May 22 , 2017 , it was announced by Starship that Sistar would be reportedly disbanding after 7 years.

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb29884c9e77c0008d924bd_2（REFUTES）
On May 23 , 2017 , it was announced by Starship that Sistar would be reportedly disbanding after 7 years.

## vit · 5eafed7ec9e77c0009ce0c82_4

In the first nine months of 2015 , more than 300 i8s and over 1,000 i3s were registered .

**T1**
- page [Topic]: BMW i8
**T2 增量**
- excerpt [Partial target excerpt]: were registered in Germany during the first
**T3 关键证据**
- target [Target snapshot: BMW i8]: A total of 1,422 i3s and 350 i8s were registered in Germany during the first nine months of 2015. ; Switzerland

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eafed7ec9e77c0009ce0c82_3（REFUTES）
A total of 259 i8s and 989 i3s were registered in Germany during the first half of 2015. ; Switzerland

## vit · 5eafed81c9e77c0009ce1af8_2

The video game Grand Theft Auto : Vice City was the best-selling PlayStation 2 game .

**T1**
- page [Topic]: Grand Theft Auto-COLON- Vice City
**T2 增量**
- excerpt [Partial target excerpt]: By March 2008 , the game had sold 17.5 million units worldwide , making it the
**T3 关键证据**
- target [Target snapshot: Grand Theft Auto-COLON- Vice City]: By March 2008 , the game had sold 17.5 million units worldwide , making it the second best-selling PlayStation 2 game.

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eafed81c9e77c0009ce1af8_1（SUPPORTS）
By March 2008 , the game had sold 17.5 million units worldwide , making it the best-selling PlayStation 2 game.

## vit · 5eb29888c9e77c0008d93528_3

Djurgårdens won the cup 5 times .

**T1**
- page [Topic]: Djurgårdens IF Fotboll
**T2 增量**
- excerpt [Partial target excerpt]: Formed in 1891 and playing in the first Swedish tier , Allsvenskan , the club has won the league eleven times and the cup
**T3 关键证据**
- target [Target snapshot: Djurgårdens IF Fotboll]: Formed in 1891 and playing in the first Swedish tier , Allsvenskan , the club has won the league eleven times and the cup four times .

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eb29888c9e77c0008d93528_4（SUPPORTS）
Formed in 1891 and playing in the first Swedish tier , Allsvenskan , the club has won the league eleven times and the cup five times .

## vit · 5eafed7ec9e77c0009ce0f4c_3

In its first weekend , Dirty Grandpa earned below $ 11.3 million .

**T1**
- page [Topic]: Dirty Grandpa
**T2 增量**
- excerpt [Partial target excerpt]: million in its opening weekend , finishing 4th at the box office.
**T3 关键证据**
- target [Target snapshot: Dirty Grandpa]: It went on to gross $ 11.5 million in its opening weekend , finishing 4th at the box office.

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eafed7ec9e77c0009ce0f4c_4（SUPPORTS）
It went on to gross $ 11.1 million in its opening weekend , finishing 4th at the box office.

## vit · 5ebbf32bc9e77c0009295497_4

There were more than 2 installments in the Jumanji series .

**T1**
- page [Topic]: Jumanji-COLON- Welcome to the Jungle
**T2 增量**
- excerpt [Partial target excerpt]: , which was based on the 1981 children 's book of the same name by Chris Van Allsburg .
**T3 关键证据**
- target [Target snapshot: Jumanji-COLON- Welcome to the Jungle]: It is the third installment of the Jumanji franchise , after Zathura : A Space Adventure ( 2005 ) and a direct sequel to Jumanji ( 1995 ) , which was based on the 1981 children 's book of the same name by Chris Van Allsburg .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5ebbf32bc9e77c0009295497_3（REFUTES）
It is a direct sequel to Jumanji ( 1995 ) and the second installment of the Jumanji franchise , which was based on the 1981 children 's book of the same name by Chris Van Allsburg .

## vit · 5eb29883c9e77c0008d923d1_4

Gareth Gates has sold over 3 million records in the UK .

**T1**
- page [Topic]: Gareth Gates
**T2 增量**
- excerpt [Partial target excerpt]: records in the UK .
**T3 关键证据**
- target [Target snapshot: Gareth Gates]: Gates has sold over 3.5 million records in the UK .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb29883c9e77c0008d923d1_3（REFUTES）
Gates has sold 3 records in the UK .

## vit · 5eb29887c9e77c0008d92f50_4

In the TV series Preacher , Eugene learns that Hitler 's worst memory dates back to before 1919 .

**T1**
- page [Topic]: Preacher -LRB-TV series-RRB-
**T2 增量**
- excerpt [Partial target excerpt]: Meanwhile in Hell , the cells keep breaking down , and in down times , Eugene bonds with Hitler and learns that his worst memory is
**T3 关键证据**
- target [Target snapshot: Preacher -LRB-TV series-RRB-]: Meanwhile in Hell , the cells keep breaking down , and in down times , Eugene bonds with Hitler and learns that his worst memory is 1918 Munich , when he met an art gallery owner .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb29887c9e77c0008d92f50_3（REFUTES）
Meanwhile in Hell , the cells keep breaking down , and in down times , Eugene bonds with Hitler and learns that his worst memory is 1919 Munich , when he met an art gallery owner .

## vit · 5eb9573cc9e77c0008fa1d18_1

Remember the Titans ' soundtrack was released on September 29 , 2000 .

**T1**
- page [Topic]: Remember the Titans
**T2 增量**
- excerpt [Partial target excerpt]: , the film 's soundtrack was released by Walt Disney Records .
**T3 关键证据**
- target [Target snapshot: Remember the Titans]: On September 29 , 2000 , the film 's soundtrack was released by Walt Disney Records .

完整材料参考答案：SUPPORTS

仅复核侧可见的另一来源记录：5eb9573cc9e77c0008fa1d18_2（REFUTES）
On September 29 , 2005 , the film 's soundtrack was released by Walt Disney Records .

## vit · 5eb29888c9e77c0008d937b3_2

The Equalizer 2 earned less than $ 38 million .

**T1**
- page [Topic]: The Equalizer 2
**T2 增量**
- excerpt [Partial target excerpt]: million and received mixed reviews from critics , who praised Washington 's performance and the action sequences but criticized the pacing and messy plot.
**T3 关键证据**
- target [Target snapshot: The Equalizer 2]: The film has grossed $ 39 million and received mixed reviews from critics , who praised Washington 's performance and the action sequences but criticized the pacing and messy plot.

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eb29888c9e77c0008d937b3_1（SUPPORTS）
The film has grossed $ 35 million and received mixed reviews from critics , who praised Washington 's performance and the action sequences but criticized the pacing and messy plot.

## vit · 5eb29887c9e77c0008d92d3a_2

Based on less than 10 reviewers , All The Money In The World scored below 90 % .

**T1**
- page [Topic]: All the Money in the World
**T2 增量**
- excerpt [Partial target excerpt]: On Rotten Tomatoes , the film has an approval rating of
**T3 关键证据**
- target [Target snapshot: All the Money in the World]: On Rotten Tomatoes , the film has an approval rating of 92 % based on 12 reviews , with an average rating of 7.5/10 .

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eb29887c9e77c0008d92d3a_1（SUPPORTS）
On Rotten Tomatoes , the film has an approval rating of 88 % based on 9 reviews , with an average rating of 7.3/10 .

## vit · 5eb29889c9e77c0008d9406a_2

Chapter 2 of Transformers : Cyberverse will be broadcast before February 10 .

**T1**
- page [Topic]: Transformers-COLON- Cyberverse
**T2 增量**
- excerpt [Partial target excerpt]: Chapter 2 is set to air february
**T3 关键证据**
- target [Target snapshot: Transformers-COLON- Cyberverse]: Chapter 2 is set to air february 20

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eb29889c9e77c0008d9406a_1（SUPPORTS）
Chapter 2 is set to air february 3

## vit · 5eb9573cc9e77c0008fa1d40_2

Aamna Sharif was born in the 1960s .

**T1**
- page [Topic]: Aamna Sharif
**T2 增量**
- excerpt [Partial target excerpt]: in Mumbai , Maharashtra to an Indian father and a Persian-Bahraini mother .
**T3 关键证据**
- target [Target snapshot: Aamna Sharif]: Sharif was born in 16 July 1981 in Mumbai , Maharashtra to an Indian father and a Persian-Bahraini mother .

完整材料参考答案：REFUTES

仅复核侧可见的另一来源记录：5eb9573cc9e77c0008fa1d40_1（SUPPORTS）
Sharif was born in 16 July 1967 in Mumbai , Maharashtra to an Indian father and a Persian-Bahraini mother .

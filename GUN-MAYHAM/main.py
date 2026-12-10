import pygame

import math
import asyncio





pygame.init()





# Game settings

WIDTH = 800

HEIGHT = 600

FPS = 60





# Colors

BLACK = (25, 27, 32)

WHITE = (240, 240, 240)

BLUE = (70, 160, 255)

RED = (255, 85, 85)

GRAY = (100, 105, 115)

YELLOW = (255, 220, 70)

GREEN = (90, 220, 130)





screen = pygame.display.set_mode((WIDTH, HEIGHT))

clock = pygame.time.Clock()

font = pygame.font.Font(None, 28)

small_font = pygame.font.Font(None, 22)





FLOOR_Y = 540









platforms = [

  pygame.Rect(0, FLOOR_Y, WIDTH, HEIGHT - FLOOR_Y),

  pygame.Rect(120, 430, 180, 15),

  pygame.Rect(500, 430, 180, 15),

  pygame.Rect(300, 340, 200, 15)

]









class Bullet:

  def __init__(self, x, y, direction, color):

      self.position = pygame.Vector2(x, y)

      self.velocity = direction.normalize() * 8

      self.color = color





  def update(self):

      self.position += self.velocity





  def draw(self):

      pygame.draw.circle(screen, self.color, (int(self.position.x), int(self.position.y)), 5)









class Player:

  def __init__(self, x, y):

      self.position = pygame.Vector2(x, y)

      self.velocity = pygame.Vector2(0, 0)

      self.acceleration = pygame.Vector2(0, 0)

      self.size = pygame.Vector2(35, 45)

      self.body = pygame.Rect(int(self.position.x), int(self.position.y), int(self.size.x), int(self.size.y))

      self.health = 5

      self.on_ground = False

      self.facing = pygame.Vector2(1, 0)

      self.cooldown = 0





  def update(self, keys):

      # Set acceleration from the movement keys

      self.acceleration = pygame.Vector2(0, 0.5) # Gravity

      if keys[pygame.K_a] or keys[pygame.K_LEFT]:

          self.acceleration.x = -0.6

      if keys[pygame.K_d] or keys[pygame.K_RIGHT]:

          self.acceleration.x = 0.6





      # Jump upward velocity

      if (keys[pygame.K_w] or keys[pygame.K_UP]) and self.on_ground:

          self.velocity.y = -12

          self.on_ground = False





      #velocity changes by acceleration

      self.velocity += self.acceleration

      self.velocity.x = max(-4, min(self.velocity.x, 4))





      #friction

      moveleft = keys[pygame.K_a] or keys[pygame.K_LEFT]

      moveright = keys[pygame.K_d] or keys[pygame.K_RIGHT]

      if not moveleft and not moveright:

       self.velocity.x *= 0.82



      #Position changes by velocity

      self.position += self.velocity

      self.body.x = self.position.x

      self.body.y = self.position.y





      #Player stay inside screen

      self.position.x = max(0, min(self.position.x, WIDTH - self.size.x))









      # Aim toward the mouse using angles

      center = self.position + self.size / 2

      mouse = pygame.Vector2(pygame.mouse.get_pos())

      direction = mouse - center

      if direction.length() > 0:

          angle = math.atan2(direction.y, direction.x)

          self.facing = pygame.Vector2(math.cos(angle), math.sin(angle))





      if self.cooldown > 0:

          self.cooldown -= 1





      #Player on platform

      for platform in platforms:

           if self.body.colliderect(platform):



               if self.velocity.y > 0:

                   self.body.bottom = platform.top

                   self.velocity.y = 0

                   self.on_ground = True



               elif self.velocity.y < 0:

                   self.body.top = platform.bottom

                   self.velocity.y = 0



               self.position.y = self.body.y





  #Draws bullets to player

  def shoot(self, bullets):

      if self.cooldown == 0:

          center = self.position + self.size / 2

          start = center + self.facing * 22

          bullets.append(Bullet(start.x, start.y, self.facing, BLUE))

          self.cooldown = 15



  #DRAWS PLAYER

  def draw(self):

      pygame.draw.rect(screen, BLUE, self.body)

      center = self.position + self.size / 2

      end = center + self.facing * 28

      pygame.draw.line(screen, WHITE, center, end, 5)



























class AI:

   def __init__(self, x, y):

       self.position = pygame.Vector2(x, y)

       self.velocity = pygame.Vector2(0, 0)

       self.acceleration = pygame.Vector2(0, 0)

       self.size = pygame.Vector2(35, 45)

       self.body = pygame.Rect(int(self.position.x), int(self.position.y), int(self.size.x), int(self.size.y))

       self.health = 5

       self.on_ground = False

       self.facing = pygame.Vector2(-1, 0)

       self.cooldown = 0

       self.jump_cooldown = 0



       self.view_distance = 500

       self.field_of_view = 120

       self.last_decision = "PATROL"



   def update(self, player, platforms):



       player_center = player.position + player.size / 2

       my_center = self.position + self.size / 2



       to_player = player_center - my_center

       distance = to_player.length()



       if distance > 0:

           direction = to_player.normalize()

       else:

           direction = pygame.Vector2(0, 0)





       dot_value = self.facing.dot(direction)

       fov_limit = math.cos(math.radians(self.field_of_view / 2))



       can_see_player = (

           distance <= self.view_distance

           and dot_value >= fov_limit

       )



       # Gravity

       self.acceleration = pygame.Vector2(0, 0.5)



       # AI decisions

       if can_see_player:



           self.last_decision = "ATTACK"

           self.facing = direction



           # Chase player

           if abs(to_player.x) > 100:

               self.acceleration.x = 0.35 if to_player.x > 0 else -0.35

           else:

               self.velocity.x *= 0.85



           # Jump toward higher platforms

           if (

               to_player.y < -55

               and self.on_ground

               and self.jump_cooldown == 0

           ):

               self.velocity.y = -11

               self.on_ground = False

               self.jump_cooldown = 40



       else:

           self.last_decision = "PATROL"



           # Patrol

           self.acceleration.x = 0.18 * self.facing.x



           if self.position.x <= 0:

               self.facing = pygame.Vector2(1, 0)



           elif self.position.x + self.size.x >= WIDTH:

               self.facing = pygame.Vector2(-1, 0)



           # Turn toward nearby player

           if distance < self.view_distance:

               if to_player.x > 0:

                   self.facing = pygame.Vector2(1, 0)

               else:

                   self.facing = pygame.Vector2(-1, 0)





       self.velocity += self.acceleration

       self.velocity.x = max(-2.5, min(self.velocity.x, 2.5))



       self.position += self.velocity



       # Screen boundaries

       self.position.x = max(

           0,

           min(self.position.x, WIDTH - self.size.x)

       )



       # Synchronize rectangle

       self.body.x = self.position.x

       self.body.y = self.position.y



       # Platform collisions

       self.on_ground = False



       for platform in platforms:



           if self.body.colliderect(platform):



               if self.velocity.y > 0:

                   self.body.bottom = platform.top

                   self.velocity.y = 0

                   self.on_ground = True



               elif self.velocity.y < 0:

                   self.body.top = platform.bottom

                   self.velocity.y = 0



               self.position.y = self.body.y



       # Floor collision

       if self.body.bottom >= FLOOR_Y:

           self.body.bottom = FLOOR_Y

           self.position.y = self.body.y

           self.velocity.y = 0

           self.on_ground = True



       # Cooldowns

       if self.cooldown > 0:

           self.cooldown -= 1



       if self.jump_cooldown > 0:

           self.jump_cooldown -= 1



   def shoot(self, bullets, player):



       if self.last_decision == "ATTACK" and self.cooldown == 0:



           my_center = self.position + self.size / 2

           player_center = player.position + player.size / 2



           direction = player_center - my_center

           distance = direction.length()



           if 0 < distance <= self.view_distance:



               direction = direction.normalize()

               start = my_center + direction * 22



               bullets.append(

                   Bullet(start.x, start.y, direction, RED)

               )



               self.cooldown = 45



   def draw(self):



       pygame.draw.rect(screen, RED, self.body)



       center = self.position + self.size / 2

       end = center + self.facing * 28



       pygame.draw.line(screen, WHITE, center, end, 5)





# Bullet collision with fighter

def touching(bullet, fighter):



   box = pygame.Rect(

       int(fighter.position.x),

       int(fighter.position.y),

       int(fighter.size.x),

       int(fighter.size.y)

   )



   return box.collidepoint(

       int(bullet.position.x),

       int(bullet.position.y)

   )









player_score = 0

ai_score = 0

round_number = 1



round_over = False

match_over = False

winner = ""





def start_round(number):



   global player, enemy, bullets



   bullets = []



   if len(platforms) >= 2:



       player_platform = platforms[(number - 1) % len(platforms)]

       enemy_platform = platforms[number % len(platforms)]



       player_x = player_platform.left + 20

       player_y = player_platform.top - 45



       enemy_x = enemy_platform.right - 55

       enemy_y = enemy_platform.top - 45



   else:

       player_x = 150

       player_y = FLOOR_Y - 45



       enemy_x = 600

       enemy_y = FLOOR_Y - 45



   player = Player(player_x, player_y)

   enemy = AI(enemy_x, enemy_y)

start_round(round_number)



async def main():
    # These values are shared with start_round() and the game state above.
    # Declaring them global prevents Python from treating them as local
    # variables when they are updated inside the event loop.
    global player_score, ai_score, round_number
    global round_over, match_over, winner

    running = True



    while running:



       clock.tick(FPS)

       keys = pygame.key.get_pressed()



       for event in pygame.event.get():



           if event.type == pygame.QUIT:

               running = False



           if event.type == pygame.KEYDOWN:



               if event.key == pygame.K_ESCAPE:

                   running = False



               if event.key == pygame.K_SPACE and not round_over and not match_over:

                   player.shoot(bullets)



               if event.key == pygame.K_RETURN and round_over and not match_over:



                   round_number += 1

                   round_over = False

                   start_round(round_number)



               if event.key == pygame.K_r and match_over:



                   player_score = 0

                   ai_score = 0

                   round_number = 1

                   round_over = False

                   match_over = False

                   winner = ""



                   start_round(round_number)



           if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

               if not round_over and not match_over:

                   player.shoot(bullets)



       # UPDATE GAME

       if not round_over and not match_over:



           player.update(keys)



           enemy.update(player, platforms)

           enemy.shoot(bullets, player)



           # Update bullets

           for bullet in bullets[:]:



               bullet.update()



               if (

                   bullet.position.x < 0

                   or bullet.position.x > WIDTH

                   or bullet.position.y < 0

                   or bullet.position.y > HEIGHT

               ):

                   bullets.remove(bullet)

                   continue



               if bullet.color == BLUE and touching(bullet, enemy):



                   enemy.health -= 1

                   bullets.remove(bullet)



               elif bullet.color == RED and touching(bullet, player):



                   player.health -= 1

                   bullets.remove(bullet)



           # Check round winner

           if player.health <= 0:



               ai_score += 1

               round_over = True



           elif enemy.health <= 0:



               player_score += 1

               round_over = True



           # Check match winner

           if player_score >= 3:



               match_over = True

               winner = "YOU WON THE MATCH!"



           elif ai_score >= 3:



               match_over = True

               winner = "AI WON THE MATCH!"



       # DRAW GAME

       screen.fill(BLACK)



       for platform in platforms:

           pygame.draw.rect(screen, GRAY, platform)



       player.draw()

       enemy.draw()



       for bullet in bullets:

           bullet.draw()



       # Health

       screen.blit(

           font.render("Player health: " + str(player.health), True, WHITE),

           (15, 15)

       )



       screen.blit(

           font.render("AI health: " + str(enemy.health), True, WHITE),

           (15, 45)

       )



       # Score

       score_text = "YOU: " + str(player_score) + "  AI: " + str(ai_score)



       screen.blit(

           font.render(score_text, True, YELLOW),

           (WIDTH // 2 - 90, 15)

       )



       screen.blit(

           font.render("ROUND " + str(round_number), True, WHITE),

           (WIDTH // 2 - 65, 50)

       )



       # AI decision

       screen.blit(

           small_font.render(

               "AI decision: " + enemy.last_decision,

               True,

               GREEN

           ),

           (15, 75)

       )



       # Controls

       screen.blit(

           font.render(

               "A/D move  W jump  Mouse aim  Click/SPACE shoot",

               True,

               WHITE

           ),

           (15, HEIGHT - 35)

       )



       # Round winner

       if round_over and not match_over:



           if player.health <= 0:

               message = "AI WINS THE ROUND!"

           else:

               message = "YOU WIN THE ROUND!"



           text = font.render(message, True, YELLOW)



           screen.blit(

               text,

               (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 25)

           )



           screen.blit(

               small_font.render(

                   "Press ENTER for next round",

                   True,

                   WHITE

               ),

               (WIDTH // 2 - 105, HEIGHT // 2 + 15)

           )



       # Match winner

       if match_over:



           text = font.render(winner, True, YELLOW)



           screen.blit(

               text,

               (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 20)

           )



           screen.blit(

               font.render("Press R to play again", True, WHITE),

               (WIDTH // 2 - 115, HEIGHT // 2 + 25)

           )



       pygame.display.flip()
       await asyncio.sleep(0)



    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())

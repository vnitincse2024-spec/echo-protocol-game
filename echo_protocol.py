#!/usr/bin/env python3
"""
Echo Protocol - A Wave-Based Network Defense Game
GitHub Game Off 2025 - Theme: WAVES

Defend your network from incoming cyberattack waves!
Use WASD to move, SPACE to shoot defensive signals.
"""

import pygame
import math
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
FPS = 60

# Colors (Synthwave theme)
BLACK = (10, 10, 30)
CYAN = (0, 255, 255)
PINK = (255, 0, 128)
PURPLE = (138, 43, 226)
GREEN = (0, 255, 128)
RED = (255, 50, 50)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)

# Setup display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Echo Protocol - Wave Defense")
clock = pygame.time.Clock()

# Game variables
player_pos = [WIDTH // 2, HEIGHT - 100]
player_speed = 5
player_health = 100

defense_waves = []
attack_waves = []

score = 0
wave_number = 1
enemies_per_wave = 3
spawn_timer = 0
enemies_spawned = 0

game_over = False
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)


class DefenseWave:
    """Player's defensive signal wave"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 7
        self.radius = 8
        self.color = CYAN
        
    def move(self):
        self.y -= self.speed
        
    def draw(self, surface):
        # Draw wave with trail effect
        for i in range(3):
            alpha_radius = self.radius + i * 4
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y + i * 10)), alpha_radius, 2)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)


class AttackWave:
    """Enemy cyberattack wave"""
    def __init__(self, x, y, wave_type):
        self.x = x
        self.y = y
        self.speed = 2 + (wave_number * 0.3)
        self.radius = 12
        self.wave_type = wave_type
        self.health = 2
        
        # Different attack types
        if wave_type == "DDoS":
            self.color = RED
            self.health = 3
        elif wave_type == "Malware":
            self.color = PINK
            self.health = 2
        else:  # Phishing
            self.color = YELLOW
            self.health = 1
            
        # Sine wave motion
        self.angle = random.uniform(0, 360)
        self.amplitude = random.randint(30, 50)
        
    def move(self):
        self.y += self.speed
        self.angle += 3
        self.x += math.sin(math.radians(self.angle)) * 2
        
    def draw(self, surface):
        # Draw wave with pulsing effect
        pulse = abs(math.sin(self.angle * 0.1)) * 4
        for i in range(2):
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.radius + pulse + i * 3), 2)
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.radius))


def spawn_attack_wave():
    """Spawn a new attack wave"""
    x = random.randint(50, WIDTH - 50)
    wave_types = ["DDoS", "Malware", "Phishing"]
    wave_type = random.choice(wave_types)
    attack_waves.append(AttackWave(x, -20, wave_type))


def check_collisions():
    """Check for collisions between defense and attack waves"""
    global score
    
    for defense in defense_waves[:]:
        for attack in attack_waves[:]:
            dist = math.sqrt((defense.x - attack.x)**2 + (defense.y - attack.y)**2)
            if dist < defense.radius + attack.radius:
                attack.health -= 1
                if defense in defense_waves:
                    defense_waves.remove(defense)
                if attack.health <= 0:
                    if attack in attack_waves:
                        attack_waves.remove(attack)
                    score += 10
                break


def draw_grid():
    """Draw cyberpunk grid background"""
    for x in range(0, WIDTH, 40):
        pygame.draw.line(screen, (30, 30, 60), (x, 0), (x, HEIGHT), 1)
    for y in range(0, HEIGHT, 40):
        pygame.draw.line(screen, (30, 30, 60), (0, y), (WIDTH, y), 1)


def draw_player():
    """Draw the player (network node)"""
    # Draw player as a network node
    pygame.draw.circle(screen, GREEN, (int(player_pos[0]), int(player_pos[1])), 20)
    pygame.draw.circle(screen, CYAN, (int(player_pos[0]), int(player_pos[1])), 20, 3)
    
    # Draw connections (aesthetic)
    for angle in range(0, 360, 90):
        end_x = player_pos[0] + math.cos(math.radians(angle)) * 15
        end_y = player_pos[1] + math.sin(math.radians(angle)) * 15
        pygame.draw.line(screen, CYAN, player_pos, (end_x, end_y), 2)


def draw_hud():
    """Draw heads-up display"""
    # Health bar
    pygame.draw.rect(screen, RED, (10, 10, 200, 20))
    pygame.draw.rect(screen, GREEN, (10, 10, player_health * 2, 20))
    pygame.draw.rect(screen, WHITE, (10, 10, 200, 20), 2)
    
    # Score
    score_text = small_font.render(f"Score: {score}", True, CYAN)
    screen.blit(score_text, (10, 40))
    
    # Wave number
    wave_text = small_font.render(f"Wave: {wave_number}", True, PINK)
    screen.blit(wave_text, (10, 65))
    
    # Instructions
    inst_text = small_font.render("WASD: Move | SPACE: Shoot", True, WHITE)
    screen.blit(inst_text, (WIDTH - 300, 10))


def main():
    global player_pos, player_health, score, wave_number, enemies_per_wave
    global spawn_timer, enemies_spawned, game_over
    
    running = True
    shoot_cooldown = 0
    
    while running:
        clock.tick(FPS)
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r and game_over:
                    # Restart game
                    player_health = 100
                    score = 0
                    wave_number = 1
                    enemies_per_wave = 3
                    enemies_spawned = 0
                    attack_waves.clear()
                    defense_waves.clear()
                    player_pos = [WIDTH // 2, HEIGHT - 100]
                    game_over = False
        
        if not game_over:
            # Player movement
            keys = pygame.key.get_pressed()
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                player_pos[0] -= player_speed
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                player_pos[0] += player_speed
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                player_pos[1] -= player_speed
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                player_pos[1] += player_speed
            
            # Keep player in bounds
            player_pos[0] = max(30, min(WIDTH - 30, player_pos[0]))
            player_pos[1] = max(30, min(HEIGHT - 30, player_pos[1]))
            
            # Shooting
            if keys[pygame.K_SPACE] and shoot_cooldown == 0:
                defense_waves.append(DefenseWave(player_pos[0], player_pos[1]))
                shoot_cooldown = 10
            
            if shoot_cooldown > 0:
                shoot_cooldown -= 1
            
            # Spawn attack waves
            spawn_timer += 1
            if spawn_timer > 60 and enemies_spawned < enemies_per_wave:
                spawn_attack_wave()
                enemies_spawned += 1
                spawn_timer = 0
            
            # Check if wave is complete
            if enemies_spawned >= enemies_per_wave and len(attack_waves) == 0:
                wave_number += 1
                enemies_per_wave += 2
                enemies_spawned = 0
            
            # Update defense waves
            for wave in defense_waves[:]:
                wave.move()
                if wave.y < -10:
                    defense_waves.remove(wave)
            
            # Update attack waves
            for wave in attack_waves[:]:
                wave.move()
                # Check if attack reaches player
                dist = math.sqrt((wave.x - player_pos[0])**2 + (wave.y - player_pos[1])**2)
                if dist < 30:
                    player_health -= 10
                    attack_waves.remove(wave)
                elif wave.y > HEIGHT + 20:
                    attack_waves.remove(wave)
            
            # Check collisions
            check_collisions()
            
            # Check game over
            if player_health <= 0:
                game_over = True
        
        # Drawing
        screen.fill(BLACK)
        draw_grid()
        
        if not game_over:
            # Draw all game objects
            draw_player()
            
            for wave in defense_waves:
                wave.draw(screen)
            
            for wave in attack_waves:
                wave.draw(screen)
            
            draw_hud()
        else:
            # Game over screen
            game_over_text = font.render("NETWORK BREACHED!", True, RED)
            final_score_text = font.render(f"Final Score: {score}", True, CYAN)
            restart_text = small_font.render("Press R to Restart or ESC to Quit", True, WHITE)
            
            screen.blit(game_over_text, (WIDTH // 2 - 180, HEIGHT // 2 - 50))
            screen.blit(final_score_text, (WIDTH // 2 - 140, HEIGHT // 2))
            screen.blit(restart_text, (WIDTH // 2 - 180, HEIGHT // 2 + 50))
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    print("=" * 50)
    print("ECHO PROTOCOL - Network Defense")
    print("GitHub Game Off 2025 - Theme: WAVES")
    print("=" * 50)
    print("\nDefend your network from cyberattack waves!")
    print("\nControls:")
    print("  WASD / Arrow Keys: Move")
    print("  SPACE: Shoot defensive signals")
    print("  ESC: Quit")
    print("\nStarting game...\n")
    main()

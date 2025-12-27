"""
SNAKE GAME 
MADE BY: FAHAD LUKODA (VU-BSF-2411-1434-DAY)
         WITTY SHALUAH NAMUGERWA (VU-BSF-2311-0649-DAY)
MODULE: Computer Game Development
"""

import pygame
import sys
import random
import math
import json
import os
from enum import Enum
from typing import List, Tuple

# GAME ARCHITECTURE
class GameState(Enum):
    """Game states as per architecture requirements"""
    START_MENU = 1
    GAMEPLAY = 2
    GAME_OVER = 3
    PAUSED = 4
    INSTRUCTIONS = 5

# SNAKE CLASS
class Snake:
    def __init__(self, grid_size: int = 30):
        # Snake properties
        self.grid_size = grid_size
        self.reset()
        
        # Movement properties
        self.directions = {
            pygame.K_UP: (0, -1),
            pygame.K_DOWN: (0, 1),
            pygame.K_LEFT: (-1, 0),
            pygame.K_RIGHT: (1, 0)
        }
        
        # Opposite directions
        self.opposite_directions = {
            (0, -1): (0, 1),   # Up <-> Down
            (0, 1): (0, -1),   # Down <-> Up
            (-1, 0): (1, 0),   # Left <-> Right
            (1, 0): (-1, 0)    # Right <-> Left
        }
        
        # Visual properties
        self.head_color = (50, 255, 100)     # Bright green head
        self.body_color = (50, 200, 80)      # Slightly darker body
        self.eye_color = (255, 255, 255)     # White eyes
        self.pupil_color = (0, 0, 0)         # Black pupils
        
        # Animation properties
        self.movement_progress = 0.0
        self.speed = 0.1  # Movement speed (0-1)
    
    def reset(self):
        """Reset snake to initial state"""
        # Start in the middle of the screen
        start_x = 10
        start_y = 10
        
        self.body = [(start_x, start_y), 
                     (start_x - 1, start_y), 
                     (start_x - 2, start_y)]
        self.direction = (1, 0)  
        self.next_direction = (1, 0)
        self.grow_pending = 0
        self.score = 0
        self.length = 3
    
    def change_direction(self, new_direction: Tuple[int, int]):
        """Change snake direction with validation"""
        # Prevent 180-degree turns
        if new_direction != self.opposite_directions.get(self.direction):
            self.next_direction = new_direction
    
    def move(self):
        """Move snake forward"""
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        
        self.body.insert(0, new_head)
        
        if self.grow_pending > 0:
            self.grow_pending -= 1
            self.length += 1
        else:
            self.body.pop()
    
        self.movement_progress = (self.movement_progress + self.speed) % 1.0
    
    def grow(self, amount: int = 1):
        """Grow snake by specified amount"""
        self.grow_pending += amount
    
    def check_self_collision(self) -> bool:
        """Check if snake collides with itself"""
        return self.body[0] in self.body[1:]
    
    def get_head_position(self) -> Tuple[int, int]:
        """Get current head position"""
        return self.body[0]
    
    def get_head_pixel_position(self, grid_size: int) -> Tuple[float, float]:
        """Get interpolated head position for smooth animation"""
        if len(self.body) < 2:
            return self.body[0][0] * grid_size, self.body[0][1] * grid_size
        
        head_x, head_y = self.body[0]
        prev_x, prev_y = self.body[1]
        
        interp_x = head_x + (prev_x - head_x) * self.movement_progress
        interp_y = head_y + (prev_y - head_y) * self.movement_progress
        
        return interp_x * grid_size, interp_y * grid_size
    
    def draw(self, screen: pygame.Surface, grid_size: int, offset_x: int, offset_y: int):
        """Draw snake with smooth animation"""
        for i, (segment_x, segment_y) in enumerate(self.body):
            x = offset_x + segment_x * grid_size
            y = offset_y + segment_y * grid_size
            
            color = self.head_color if i == 0 else self.body_color
        
            segment_rect = pygame.Rect(x + 2, y + 2, grid_size - 4, grid_size - 4)
            pygame.draw.rect(screen, color, segment_rect, border_radius=8)
            
            # Body segments highlight
            if i > 0:
                highlight_rect = pygame.Rect(x + 4, y + 4, grid_size - 8, grid_size - 8)
                highlight_color = tuple(min(255, c + 30) for c in color)
                pygame.draw.rect(screen, highlight_color, highlight_rect, 
                               border_radius=5, width=2)
        
        # Draw animated head
        if self.body:
            head_x, head_y = self.get_head_pixel_position(grid_size)
            head_x += offset_x
            head_y += offset_y
            
            head_rect = pygame.Rect(head_x + 2, head_y + 2, grid_size - 4, grid_size - 4)
            pygame.draw.rect(screen, self.head_color, head_rect, border_radius=10)
            
            # Draw glow effect around head
            glow_surf = pygame.Surface((grid_size + 8, grid_size + 8), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*self.head_color[:3], 50), 
                           glow_surf.get_rect(), border_radius=12)
            screen.blit(glow_surf, (head_x - 4, head_y - 4))
            
            # Draw eyes
            dx, dy = self.direction
            eye_size = grid_size // 5
            
            if dx != 0:  # Moving horizontally
                eye1_x = head_x + (grid_size - eye_size - 6) if dx > 0 else head_x + 6
                eye2_x = eye1_x
                eye1_y = head_y + grid_size // 3
                eye2_y = head_y + 2 * grid_size // 3
            else:  # Moving vertically
                eye1_x = head_x + grid_size // 3
                eye2_x = head_x + 2 * grid_size // 3
                eye1_y = head_y + (grid_size - eye_size - 6) if dy > 0 else head_y + 6
                eye2_y = eye1_y
            
            # Draw eye whites
            pygame.draw.rect(screen, self.eye_color, 
                           (eye1_x, eye1_y, eye_size, eye_size), border_radius=eye_size//2)
            pygame.draw.rect(screen, self.eye_color, 
                           (eye2_x, eye2_y, eye_size, eye_size), border_radius=eye_size//2)
            
            # Draw pupils
            pupil_size = eye_size // 2
            pygame.draw.rect(screen, self.pupil_color,
                           (eye1_x + eye_size//2 - pupil_size//2,
                            eye1_y + eye_size//2 - pupil_size//2,
                            pupil_size, pupil_size), border_radius=pupil_size//2)
            pygame.draw.rect(screen, self.pupil_color,
                           (eye2_x + eye_size//2 - pupil_size//2,
                            eye2_y + eye_size//2 - pupil_size//2,
                            pupil_size, pupil_size), border_radius=pupil_size//2)
            
            # Draw tongue animation
            if self.movement_progress < 0.5:
                tongue_length = grid_size // 3
                tongue_x = head_x + grid_size if dx > 0 else head_x - tongue_length
                tongue_y = head_y + grid_size // 2
                
                if dx > 0: 
                    tongue_rect = (tongue_x, tongue_y, tongue_length, 3)
                elif dx < 0:
                    tongue_rect = (tongue_x, tongue_y, tongue_length, 3)
                elif dy > 0:
                    tongue_rect = (tongue_x, tongue_y, 3, tongue_length)
                else:
                    tongue_rect = (tongue_x, tongue_y, 3, tongue_length)
                
                pygame.draw.rect(screen, (255, 80, 80), tongue_rect, border_radius=2)

# FOOD CLASS
class Food:
    def __init__(self, grid_width: int, grid_height: int):
        self.grid_width = grid_width
        self.grid_height = grid_height
        
        # Food types with different properties
        self.food_types = [
            {  # Normal food
                'color': (255, 80, 80),
                'points': 10,
                'spawn_chance': 0.7,
                'growth': 1,
                'name': 'Apple'
            },
            {  # Golden food
                'color': (255, 215, 0),
                'points': 50,
                'spawn_chance': 0.2,
                'growth': 2,
                'name': 'Golden Fruit'
            },
            {  # Speed food
                'color': (100, 200, 255),
                'points': 20,
                'spawn_chance': 0.1,
                'growth': 1,
                'name': 'Speed Berry'
            }
        ]
        
        self.position = (0, 0)
        self.animation_time = 0
        self.current_type = 0
        self.spawn_new()
    
    def spawn_new(self, snake_body: List[Tuple[int, int]] = None):
        """Spawn new food at random position"""
        if snake_body is None:
            snake_body = []
        
        max_attempts = 100
        for _ in range(max_attempts):
            new_x = random.randint(0, self.grid_width - 1)
            new_y = random.randint(0, self.grid_height - 1)
            
            if (new_x, new_y) not in snake_body:
                self.position = (new_x, new_y)
                
                # Choose food type based on spawn chance
                rand = random.random()
                cumulative_chance = 0
                for i, food_type in enumerate(self.food_types):
                    cumulative_chance += food_type['spawn_chance']
                    if rand <= cumulative_chance:
                        self.current_type = i
                        break
                
                self.animation_time = 0
                return True
        
        # Fallback if no valid position found
        self.position = (random.randint(0, self.grid_width - 1),
                        random.randint(0, self.grid_height - 1))
        return False
    
    def update(self, dt: float):
        """Update food animation"""
        self.animation_time += dt
    
    def draw(self, screen: pygame.Surface, grid_size: int, offset_x: int, offset_y: int):
        """Draw food with animations"""
        food_type = self.food_types[self.current_type]
        x = offset_x + self.position[0] * grid_size
        y = offset_y + self.position[1] * grid_size
        
        # Draw food base with shine
        food_rect = pygame.Rect(x + 3, y + 3, grid_size - 6, grid_size - 6)
        pygame.draw.rect(screen, food_type['color'], food_rect, border_radius=10)
        
        # Draw shine effect
        shine_rect = pygame.Rect(x + 5, y + 5, grid_size//3, grid_size//3)
        shine_color = tuple(min(255, c + 60) for c in food_type['color'])
        pygame.draw.rect(screen, shine_color, shine_rect, border_radius=shine_rect.width//2)
        
        # Draw sparkle animation
        sparkle_time = math.sin(self.animation_time * 5) * 0.5 + 0.5
        sparkle_size = int(3 + sparkle_time * 4)
        
        # Draw rotating sparkles
        for angle in range(0, 360, 60):
            rad = math.radians(angle + self.animation_time * 100)
            sparkle_x = x + grid_size // 2 + math.cos(rad) * (grid_size // 2 - 4)
            sparkle_y = y + grid_size // 2 + math.sin(rad) * (grid_size // 2 - 4)
            
            sparkle_color = (255, 255, 200, 150)  
            pygame.draw.circle(screen, sparkle_color,
                             (int(sparkle_x), int(sparkle_y)),
                             sparkle_size)
        
        # Draw food type indicator
        if food_type['name'] != 'Apple':
            indicator = "★" if food_type['name'] == 'Golden Fruit' else "⚡"
            font = pygame.font.Font(None, 24)
            text = font.render(indicator, True, (255, 255, 255))
            text_shadow = font.render(indicator, True, (0, 0, 0, 128))
            
            # Draw shadow
            screen.blit(text_shadow, (x + grid_size//2 - text.get_width()//2 + 1,
                                    y + grid_size//2 - text.get_height()//2 + 1))
            # Draw text
            screen.blit(text, (x + grid_size//2 - text.get_width()//2,
                             y + grid_size//2 - text.get_height()//2))
    
    def get_points(self) -> int:
        """Get points for current food type"""
        return self.food_types[self.current_type]['points']
    
    def get_growth(self) -> int:
        """Get growth amount for current food type"""
        return self.food_types[self.current_type]['growth']
    
    def get_name(self) -> str:
        """Get name of current food type"""
        return self.food_types[self.current_type]['name']

# GAME GRID CLASS
class GameGrid:
    def __init__(self, width: int = 20, height: int = 15, grid_size: int = 40):
        self.width = width
        self.height = height
        self.grid_size = grid_size
        
        self.grid_color = (50, 70, 90)
        self.border_color = (90, 110, 130)
        self.background_color = (30, 40, 55)
        
        self.obstacles = []
        
        self.pixel_width = width * grid_size
        self.pixel_height = height * grid_size
    
    def check_boundary_collision(self, position: Tuple[int, int]) -> bool:
        """Check if position is outside grid boundaries"""
        x, y = position
        return x < 0 or x >= self.width or y < 0 or y >= self.height
    
    def check_obstacle_collision(self, position: Tuple[int, int]) -> bool:
        """Check if position collides with an obstacle"""
        return position in self.obstacles
    
    def add_obstacle(self, position: Tuple[int, int]):
        """Add an obstacle at specified position"""
        if position not in self.obstacles:
            self.obstacles.append(position)
    
    def add_random_obstacles(self, count: int, snake_body: List[Tuple[int, int]], 
                           food_position: Tuple[int, int]):
        """Add random obstacles avoiding snake and food"""
        added = 0
        max_attempts = count * 10
        
        for _ in range(max_attempts):
            if added >= count:
                break
            
            x = random.randint(0, self.width - 1)
            y = random.randint(0, self.height - 1)
            position = (x, y)
            
            # Avoid snake, food, and existing obstacles
            if (position not in snake_body and 
                position != food_position and 
                position not in self.obstacles):
                self.add_obstacle(position)
                added += 1
    
    def clear_obstacles(self):
        """Remove all obstacles"""
        self.obstacles.clear()
    
    def draw(self, screen: pygame.Surface, offset_x: int, offset_y: int):
        """Draw grid background and obstacles"""
        # Draw background
        bg_rect = pygame.Rect(offset_x, offset_y, 
                            self.pixel_width, self.pixel_height)
        pygame.draw.rect(screen, self.background_color, bg_rect)
        
        # Draw subtle grid pattern
        for x in range(self.width):
            for y in range(self.height):
                cell_rect = pygame.Rect(offset_x + x * self.grid_size,
                                      offset_y + y * self.grid_size,
                                      self.grid_size, self.grid_size)
                if (x + y) % 2 == 0:
                    pygame.draw.rect(screen, (35, 45, 60), cell_rect)
        
        # Draw grid lines
        for x in range(self.width + 1):
            line_x = offset_x + x * self.grid_size
            pygame.draw.line(screen, self.grid_color,
                           (line_x, offset_y),
                           (line_x, offset_y + self.pixel_height), 1)
        
        for y in range(self.height + 1):
            line_y = offset_y + y * self.grid_size
            pygame.draw.line(screen, self.grid_color,
                           (offset_x, line_y),
                           (offset_x + self.pixel_width, line_y), 1)
        
        # Draw border
        pygame.draw.rect(screen, self.border_color,
                        (offset_x - 3, offset_y - 3,
                         self.pixel_width + 6, self.pixel_height + 6), 3, border_radius=5)
        
        # Draw obstacles
        for obstacle in self.obstacles:
            x = offset_x + obstacle[0] * self.grid_size
            y = offset_y + obstacle[1] * self.grid_size
            obstacle_rect = pygame.Rect(x + 3, y + 3, 
                                      self.grid_size - 6, self.grid_size - 6)
            
            # Draw obstacle with warning pattern
            pygame.draw.rect(screen, (120, 60, 60), obstacle_rect, border_radius=5)
            pygame.draw.rect(screen, (150, 100, 100), obstacle_rect, 2, border_radius=5)
            
            # Draw X pattern
            pygame.draw.line(screen, (200, 150, 150),
                           (x + 6, y + 6),
                           (x + self.grid_size - 6, y + self.grid_size - 6), 3)
            pygame.draw.line(screen, (200, 150, 150),
                           (x + self.grid_size - 6, y + 6),
                           (x + 6, y + self.grid_size - 6), 3)

# MAIN GAME CLASS
class SnakeGame:
    def __init__(self):
        # Initialize PyGame
        pygame.init()
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        # GAME WINDOW SETUP
        self.SCREEN_WIDTH = 1000
        self.SCREEN_HEIGHT = 800
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("Snake: The Garden Adventure")
        
        self.clock = pygame.time.Clock()
        self.FPS = 60
        
        # GAME ARCHITECTURE
        self.grid_size = 40
        self.grid = GameGrid(grid_size=self.grid_size)
        self.snake = Snake(grid_size=self.grid_size)
        self.food = Food(self.grid.width, self.grid.height)
        
        # ENHANCED UI DESIGN - Better color scheme
        self.COLORS = {
            'background': (20, 30, 50),
            'background_light': (30, 45, 70),
            'text': (220, 240, 220),
            'text_highlight': (255, 255, 200),
            'text_warning': (255, 200, 150),
            'button': (70, 140, 70),
            'button_hover': (90, 180, 90),
            'button_shadow': (50, 100, 50),
            'panel': (40, 60, 90, 200),
            'panel_light': (60, 80, 110, 220),
            'hud': (255, 255, 200),
            'highlight': (100, 255, 255),
            'glow': (100, 200, 255, 100)
        }
        
        # Fonts with better sizing
        self.font_title = pygame.font.Font(None, 72)
        self.font_subtitle = pygame.font.Font(None, 48)
        self.font_heading = pygame.font.Font(None, 36)
        self.font_body = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)
        self.font_tiny = pygame.font.Font(None, 18)
        
        # GAME STATE
        self.state = GameState.START_MENU
        self.score = 0
        self.high_score = self.load_high_score()
        self.level = 1
        self.game_time = 0
        self.last_move_time = 0
        self.move_delay = 150
        
        # NARRATIVE
        self.narrative = {
            'title': "SNAKE: THE GARDEN ADVENTURE",
            'subtitle': "Explore the Enchanted Garden",
            'story': "You are a young garden snake exploring an enchanted garden.\n"
                    "Collect magical fruits to grow and discover the garden's secrets.\n"
                    "But be careful not to get lost in the maze or bite your own tail!",
            'goal': "Explore the garden, collect fruits, and become the longest snake!"
        }
        
        # GAME PROGRESSION
        self.level_thresholds = [100, 300, 600, 1000, 1500]
        self.obstacle_counts = [0, 3, 8, 15, 25]
        
        # Calculate grid offset for centering (with proper spacing)
        self.grid_offset_x = (self.SCREEN_WIDTH - self.grid.pixel_width) // 2
        self.grid_offset_y = 120  # Fixed position to avoid overlap
        
        # Create enhanced UI buttons with better spacing
        self.buttons = self.create_buttons()
        self.mouse_pos = (0, 0)
        
        self.running = True
    
    # ENHANCED UI: Create buttons with better layout
    def create_buttons(self):
        """Create UI buttons with proper spacing"""
        button_width = 250
        button_height = 60
        start_y = 400  # Lower start position
        
        return {
            'play': {'rect': pygame.Rect((self.SCREEN_WIDTH - button_width) // 2, 
                                        start_y, button_width, button_height),
                    'text': 'PLAY GAME'},
            'instructions': {'rect': pygame.Rect((self.SCREEN_WIDTH - button_width) // 2, 
                                               start_y + 80, button_width, button_height),
                           'text': 'INSTRUCTIONS'},
            'quit': {'rect': pygame.Rect((self.SCREEN_WIDTH - button_width) // 2, 
                                        start_y + 160, button_width, button_height),
                    'text': 'QUIT GAME'},
            'restart': {'rect': pygame.Rect((self.SCREEN_WIDTH - button_width) // 2, 
                                          self.SCREEN_HEIGHT // 2 + 40, button_width, button_height),
                       'text': 'PLAY AGAIN'},
            'menu': {'rect': pygame.Rect((self.SCREEN_WIDTH - button_width) // 2, 
                                       self.SCREEN_HEIGHT // 2 + 120, button_width, button_height),
                    'text': 'MAIN MENU'}
        }
    
    # ENHANCED UI: Button drawing with effects
    def draw_button(self, button_rect, text, is_hovered=False):
        """Draw a button with shadow and hover effects"""
        # Button shadow
        shadow_rect = button_rect.move(4, 4)
        pygame.draw.rect(self.screen, self.COLORS['button_shadow'], 
                        shadow_rect, border_radius=12)
        
        # Button background
        color = self.COLORS['button_hover'] if is_hovered else self.COLORS['button']
        pygame.draw.rect(self.screen, color, button_rect, border_radius=12)
        
        # Button border
        border_color = self.COLORS['text_highlight'] if is_hovered else self.COLORS['text']
        pygame.draw.rect(self.screen, border_color, button_rect, 3, border_radius=12)
        
        # Button text
        text_surface = self.font_body.render(text, True, self.COLORS['text_highlight'])
        text_rect = text_surface.get_rect(center=button_rect.center)
        
        # Text shadow for readability
        shadow_surface = self.font_body.render(text, True, (0, 0, 0, 100))
        self.screen.blit(shadow_surface, text_rect.move(2, 2))
        self.screen.blit(text_surface, text_rect)
        
        # Glow effect on hover
        if is_hovered:
            glow_surf = pygame.Surface((button_rect.width + 20, button_rect.height + 20), 
                                      pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*self.COLORS['highlight'][:3], 50), 
                           glow_surf.get_rect(), border_radius=16)
            self.screen.blit(glow_surf, (button_rect.x - 10, button_rect.y - 10))
    
    # ENHANCED UI: Panel drawing
    def draw_panel(self, rect, alpha=200, border_radius=10):
        """Draw a semi-transparent panel"""
        panel_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (*self.COLORS['panel'][:3], alpha), 
                        panel_surf.get_rect(), border_radius=border_radius)
        pygame.draw.rect(panel_surf, self.COLORS['text'], 
                        panel_surf.get_rect(), 2, border_radius=border_radius)
        self.screen.blit(panel_surf, rect)
    
    # ENHANCED UI: Start Menu with better layout
    def draw_start_menu(self):
        """Draw start menu with proper spacing"""
        # Background with gradient effect
        for y in range(0, self.SCREEN_HEIGHT, 2):
            color_factor = y / self.SCREEN_HEIGHT
            color = (
                int(15 + color_factor * 10),
                int(25 + color_factor * 20),
                int(40 + color_factor * 15)
            )
            pygame.draw.rect(self.screen, color, (0, y, self.SCREEN_WIDTH, 2))
        
        # Draw decorative elements
        for i in range(15):
            x = (pygame.time.get_ticks() // 30 + i * 70) % (self.SCREEN_WIDTH + 100) - 50
            y = 150 + 30 * math.sin(pygame.time.get_ticks() / 1000 + i)
            size = 15 + 5 * math.sin(pygame.time.get_ticks() / 500 + i)
            pygame.draw.circle(self.screen, (100, 200, 100, 50), (int(x), int(y)), int(size))
        
        # Title section with panel
        title_panel = pygame.Rect(50, 40, self.SCREEN_WIDTH - 100, 180)
        self.draw_panel(title_panel, 180, 15)
        
        # Main title
        title = self.font_title.render(self.narrative['title'], True, self.COLORS['highlight'])
        title_shadow = self.font_title.render(self.narrative['title'], True, (0, 0, 0, 100))
        self.screen.blit(title_shadow, (self.SCREEN_WIDTH//2 - title.get_width()//2 + 3, 63))
        self.screen.blit(title, (self.SCREEN_WIDTH//2 - title.get_width()//2, 60))
        
        # Subtitle
        subtitle = self.font_subtitle.render(self.narrative['subtitle'], True, self.COLORS['text_highlight'])
        self.screen.blit(subtitle, (self.SCREEN_WIDTH//2 - subtitle.get_width()//2, 130))
        
        # Story panel with proper margins
        story_panel = pygame.Rect(100, 250, self.SCREEN_WIDTH - 200, 120)
        self.draw_panel(story_panel, 200)
        
        # Story text with line spacing
        story_lines = self.narrative['story'].split('\n')
        for i, line in enumerate(story_lines):
            story_text = self.font_body.render(line, True, self.COLORS['text'])
            self.screen.blit(story_text, 
                           (self.SCREEN_WIDTH//2 - story_text.get_width()//2, 
                            270 + i*35))
        
        # Buttons with hover effects
        for button_id, button in self.buttons.items():
            if button_id in ['play', 'instructions', 'quit']:
                is_hovered = button['rect'].collidepoint(self.mouse_pos)
                self.draw_button(button['rect'], button['text'], is_hovered)
        
        # High score panel
        hs_panel = pygame.Rect(self.SCREEN_WIDTH//2 - 150, 620, 300, 50)
        self.draw_panel(hs_panel, 180)
        hs_text = self.font_heading.render(f"HIGH SCORE: {self.high_score}", True, self.COLORS['highlight'])
        self.screen.blit(hs_text, (hs_panel.centerx - hs_text.get_width()//2,
                                 hs_panel.centery - hs_text.get_height()//2))
        
        # Controls info (moved to bottom with less opacity)
        controls_panel = pygame.Rect(10, self.SCREEN_HEIGHT - 40, 300, 30)
        self.draw_panel(controls_panel, 150)
        controls_text = self.font_tiny.render("Press SPACE to play or click buttons", True, self.COLORS['text'])
        self.screen.blit(controls_text, (20, self.SCREEN_HEIGHT - 35))
        
        # Developer credits
        credits = self.font_tiny.render("Developed by Fahad Lukoda & Witty Shaluah Namugerwa", 
                                      True, (150, 200, 255))
        self.screen.blit(credits, (self.SCREEN_WIDTH - credits.get_width() - 10, 
                                 self.SCREEN_HEIGHT - 30))
    
    # ENHANCED UI: Gameplay screen
    def draw_gameplay(self):
        """Draw gameplay screen"""
        # Background pattern
        self.screen.fill(self.COLORS['background'])
        
        # Draw subtle garden pattern
        for x in range(0, self.SCREEN_WIDTH, 60):
            for y in range(0, self.SCREEN_HEIGHT, 60):
                if (x // 60 + y // 60) % 2 == 0:
                    color = (25, 40, 65)
                else:
                    color = (30, 45, 70)
                pygame.draw.rect(self.screen, color, (x, y, 60, 60))
        
        # Draw garden title above grid
        garden_text = self.font_subtitle.render("ENCHANTED GARDEN", True, self.COLORS['highlight'])
        self.screen.blit(garden_text, (self.SCREEN_WIDTH//2 - garden_text.get_width()//2, 40))
        
        # Draw grid with proper offset
        self.grid.draw(self.screen, self.grid_offset_x, self.grid_offset_y)
        
        # Draw food
        self.food.draw(self.screen, self.grid_size, self.grid_offset_x, self.grid_offset_y)
        
        # Draw snake
        self.snake.draw(self.screen, self.grid_size, self.grid_offset_x, self.grid_offset_y)
        
        # Draw enhanced HUD
        self.draw_hud()
        
        # Draw initial instructions (fades out)
        current_time = pygame.time.get_ticks()
        if current_time < 8000:  # Show for 8 seconds
            alpha = min(255, max(0, 8000 - current_time) // 32)
            if alpha > 0:
                instructions = [
                    "Use ARROW KEYS or WASD to move",
                    "Collect fruits to grow longer",
                    "Avoid walls, obstacles, and yourself!"
                ]
                
                # Instructions panel
                instr_panel = pygame.Rect(self.SCREEN_WIDTH//2 - 200, 
                                         self.grid_offset_y + self.grid.pixel_height + 20,
                                         400, 80)
                self.draw_panel(instr_panel, alpha)
                
                for i, line in enumerate(instructions):
                    text = self.font_small.render(line, True, 
                                                (*self.COLORS['text_warning'][:3], alpha))
                    self.screen.blit(text, (self.SCREEN_WIDTH//2 - text.get_width()//2,
                                          instr_panel.y + 15 + i*20))
    
    # ENHANCED UI: HUD with better organization
    def draw_hud(self):
        """Draw heads-up display with panels"""
        # Main HUD panel at top
        hud_panel = pygame.Rect(0, 0, self.SCREEN_WIDTH, 90)
        self.draw_panel(hud_panel, 200)
        pygame.draw.line(self.screen, self.COLORS['highlight'],
                        (0, hud_panel.height), (self.SCREEN_WIDTH, hud_panel.height), 2)
        
        # Score
        score_text = self.font_heading.render(f"SCORE: {self.score}", True, self.COLORS['hud'])
        score_shadow = self.font_heading.render(f"SCORE: {self.score}", True, (0, 0, 0, 100))
        self.screen.blit(score_shadow, (31, 31))
        self.screen.blit(score_text, (30, 30))
        
        # Level
        level_text = self.font_heading.render(f"LEVEL: {self.level}", True, self.COLORS['hud'])
        level_shadow = self.font_heading.render(f"LEVEL: {self.level}", True, (0, 0, 0, 100))
        self.screen.blit(level_shadow, (self.SCREEN_WIDTH//2 - level_text.get_width()//2 + 1, 31))
        self.screen.blit(level_text, (self.SCREEN_WIDTH//2 - level_text.get_width()//2, 30))
        
        # Snake length
        length_text = self.font_heading.render(f"LENGTH: {self.snake.length}", True, self.COLORS['hud'])
        length_shadow = self.font_heading.render(f"LENGTH: {self.snake.length}", True, (0, 0, 0, 100))
        self.screen.blit(length_shadow, (self.SCREEN_WIDTH - length_text.get_width() - 19, 31))
        self.screen.blit(length_text, (self.SCREEN_WIDTH - length_text.get_width() - 20, 30))
        
        # Next level progress panel (below main HUD)
        if self.level - 1 < len(self.level_thresholds):
            next_level_score = self.level_thresholds[self.level - 1]
            progress = min(100, (self.score / next_level_score) * 100) if self.level == 1 else 100
            
            progress_panel = pygame.Rect(self.SCREEN_WIDTH//2 - 150, 95, 300, 40)
            self.draw_panel(progress_panel, 180)
            
            # Progress bar
            bar_width = 260
            bar_height = 20
            bar_x = self.SCREEN_WIDTH//2 - bar_width//2
            bar_y = 105
            
            # Background
            pygame.draw.rect(self.screen, (60, 80, 100), 
                           (bar_x, bar_y, bar_width, bar_height), border_radius=10)
            
            # Fill
            fill_width = int(bar_width * progress / 100)
            if fill_width > 0:
                fill_color = (
                    int(100 + 155 * progress / 100),
                    int(200 - 100 * progress / 100),
                    100
                )
                pygame.draw.rect(self.screen, fill_color,
                               (bar_x, bar_y, fill_width, bar_height), border_radius=10)
            
            # Progress text
            progress_text = self.font_small.render(f"Next Level: {int(progress)}%", True, self.COLORS['text'])
            self.screen.blit(progress_text, (bar_x + bar_width//2 - progress_text.get_width()//2, bar_y - 2))
        
        # Bottom info panel
        info_panel = pygame.Rect(0, self.SCREEN_HEIGHT - 50, self.SCREEN_WIDTH, 50)
        self.draw_panel(info_panel, 150)
        
        # Food info
        food_name = self.food.get_name()
        food_text = self.font_small.render(f"Current Fruit: {food_name}", True, self.COLORS['text'])
        self.screen.blit(food_text, (20, self.SCREEN_HEIGHT - 40))
        
        # Speed indicator
        speed = int((300 - self.move_delay) / 2.5)  # Convert to 0-100 scale
        speed_text = self.font_small.render(f"Speed: {speed}%", True, self.COLORS['text'])
        self.screen.blit(speed_text, (self.SCREEN_WIDTH - speed_text.get_width() - 20, self.SCREEN_HEIGHT - 40))
        
        # Controls hint
        controls_hint = self.font_tiny.render("P: Pause  |  ESC: Menu  |  M: Sound", True, self.COLORS['text_warning'])
        self.screen.blit(controls_hint, (self.SCREEN_WIDTH//2 - controls_hint.get_width()//2, self.SCREEN_HEIGHT - 38))
    
    # ENHANCED UI: Game Over screen
    def draw_game_over_screen(self):
        """Draw game over screen with overlay"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # Main game over panel
        game_over_panel = pygame.Rect(self.SCREEN_WIDTH//2 - 300, 150, 600, 400)
        self.draw_panel(game_over_panel, 220, 20)
        
        # Game over text
        game_over_text = self.font_title.render("GAME OVER", True, (255, 100, 100))
        game_over_shadow = self.font_title.render("GAME OVER", True, (0, 0, 0, 100))
        self.screen.blit(game_over_shadow, (self.SCREEN_WIDTH//2 - game_over_text.get_width()//2 + 3, 183))
        self.screen.blit(game_over_text, (self.SCREEN_WIDTH//2 - game_over_text.get_width()//2, 180))
        
        # Score panel
        score_panel = pygame.Rect(self.SCREEN_WIDTH//2 - 200, 260, 400, 120)
        self.draw_panel(score_panel, 200)
        
        # Final score
        score_text = self.font_subtitle.render(f"Final Score: {self.score}", True, self.COLORS['hud'])
        self.screen.blit(score_text, (self.SCREEN_WIDTH//2 - score_text.get_width()//2, 280))
        
        # Level reached
        level_text = self.font_body.render(f"Level Reached: {self.level}", True, self.COLORS['text'])
        self.screen.blit(level_text, (self.SCREEN_WIDTH//2 - level_text.get_width()//2, 320))
        
        # Snake length
        length_text = self.font_body.render(f"Snake Length: {self.snake.length}", True, self.COLORS['text'])
        self.screen.blit(length_text, (self.SCREEN_WIDTH//2 - length_text.get_width()//2, 350))
        
        # New high score indicator
        if self.score == self.high_score:
            hs_panel = pygame.Rect(self.SCREEN_WIDTH//2 - 180, 390, 360, 50)
            self.draw_panel(hs_panel)
            hs_text = self.font_heading.render("🎉 NEW HIGH SCORE! 🎉", True, (255, 255, 100))
            self.screen.blit(hs_text, (self.SCREEN_WIDTH//2 - hs_text.get_width()//2, 400))
        
        # Buttons
        for btn_id, btn in self.buttons.items():
            if btn_id in ['restart', 'menu']:
                is_hovered = btn['rect'].collidepoint(self.mouse_pos)
                self.draw_button(btn['rect'], btn['text'], is_hovered)
    
    # ENHANCED UI: Instructions screen
    def draw_instructions_screen(self):
        """Draw instructions screen with proper sections"""
        self.screen.fill(self.COLORS['background'])
        
        # Title panel
        title_panel = pygame.Rect(50, 40, self.SCREEN_WIDTH - 100, 100)
        self.draw_panel(title_panel, 200, 15)
        
        title = self.font_title.render("INSTRUCTIONS", True, self.COLORS['highlight'])
        title_shadow = self.font_title.render("INSTRUCTIONS", True, (0, 0, 0, 100))
        self.screen.blit(title_shadow, (self.SCREEN_WIDTH//2 - title.get_width()//2 + 3, 73))
        self.screen.blit(title, (self.SCREEN_WIDTH//2 - title.get_width()//2, 70))
        
        # Main instructions panel
        instructions_panel = pygame.Rect(50, 160, self.SCREEN_WIDTH - 100, 500)
        self.draw_panel(instructions_panel, 200)
        
        instructions = [
            "CONTROLS:",
            "────────────────────",
            "Arrow Keys or WASD : Move snake",
            "P                  : Pause game",
            "ESC                : Quit to menu",
            "M                  : Toggle sound",
            "SPACE              : Start game",
            "",
            "GAME RULES:",
            "────────────────────",
            "• Collect fruits to grow longer",
            "• Avoid walls, obstacles, and yourself",
            "• Different fruits give different points:",
            "",
            "FRUIT TYPES:",
            "────────────────────",
            "Red Apple: 10 points", "Golden Fruit: 50 points", "Speed Berry: 20 points",
            "",
            "GAME PROGRESSION:",
            "────────────────────",
            "• Score 100+ points to reach Level 2",
            "• Score 300+ points to reach Level 3",
            "• Obstacles appear in higher levels",
            "• Snake speed increases as you grow",
            "",
            "GOAL:",
            "────────────────────",
            self.narrative['goal']
        ]
        
        y_offset = 180
        section_spacing = 10
        
        for line in instructions:
            if "────────────────────" in line:
                # Draw separator line
                pygame.draw.line(self.screen, self.COLORS['text'], 
                               (100, y_offset + 10), 
                               (self.SCREEN_WIDTH - 100, y_offset + 10), 1)
                y_offset += 20
            elif line.endswith(":"):
                # Section header
                text = self.font_heading.render(line, True, self.COLORS['highlight'])
                self.screen.blit(text, (self.SCREEN_WIDTH//2 - text.get_width()//2, y_offset))
                y_offset += 35
            elif line.startswith("•") or line.startswith("🍎") or line.startswith("🌟") or line.startswith("⚡"):
                # Bullet points
                text = self.font_body.render(line, True, self.COLORS['text'])
                self.screen.blit(text, (120, y_offset))
                y_offset += 30
            elif line:
                # Regular text
                text = self.font_body.render(line, True, self.COLORS['text'])
                self.screen.blit(text, (self.SCREEN_WIDTH//2 - text.get_width()//2, y_offset))
                y_offset += 30
            else:
                # Empty line (spacing)
                y_offset += 15
        
        # Back button
        back_rect = pygame.Rect(self.SCREEN_WIDTH//2 - 125, 680, 250, 60)
        is_hovered = back_rect.collidepoint(self.mouse_pos)
        self.draw_button(back_rect, "BACK TO MENU", is_hovered)
        
        # Handle back button click
        if pygame.mouse.get_pressed()[0] and back_rect.collidepoint(self.mouse_pos):
            self.state = GameState.START_MENU
    
    # Game mechanics functions (same as before, but kept for completeness)
    def handle_input(self):
        """Process keyboard input for snake movement"""
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.snake.change_direction((0, -1))
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.snake.change_direction((0, 1))
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.snake.change_direction((-1, 0))
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.snake.change_direction((1, 0))
    
    def update_gameplay(self, current_time: int):
        """Update game state during gameplay"""
        if current_time - self.last_move_time > self.move_delay:
            self.snake.move()
            self.last_move_time = current_time
            
            # Check collisions
            self.check_collisions()
            
            # Update food animation
            self.food.update(0.1)
    
    def check_collisions(self):
        """Check all game collisions"""
        head_pos = self.snake.get_head_position()
        
        # Check food collision
        if head_pos == self.food.position:
            self.collect_food()
        
        # Check boundary collision
        if self.grid.check_boundary_collision(head_pos):
            self.game_over("Hit the wall!")
            return
        
        # Check self-collision
        if self.snake.check_self_collision():
            self.game_over("Bit your own tail!")
            return
        
        # Check obstacle collision
        if self.grid.check_obstacle_collision(head_pos):
            self.game_over("Hit an obstacle!")
            return
    
    def collect_food(self):
        """Handle food collection"""
        points = self.food.get_points()
        growth = self.food.get_growth()
        
        self.score += points
        self.snake.grow(growth)
        
        # Spawn new food
        self.food.spawn_new(self.snake.body)
        
        # Check for level progression
        self.check_level_progression()
        
        # Increase speed slightly every 5 foods
        if self.snake.length % 5 == 0:
            self.increase_speed()
    
    def increase_speed(self):
        """Gradually increase snake speed"""
        self.move_delay = max(50, self.move_delay - 5)
        self.snake.speed = min(0.3, self.snake.speed + 0.02)
    
    def check_level_progression(self):
        """Check if player has reached next level"""
        for i, threshold in enumerate(self.level_thresholds):
            if self.score >= threshold and self.level == i + 1:
                self.level_up()
                break
    
    def level_up(self):
        """Advance to next level"""
        self.level += 1
        
        # Add obstacles for this level
        if self.level - 2 < len(self.obstacle_counts):
            obstacle_count = self.obstacle_counts[self.level - 2]
            self.grid.clear_obstacles()
            self.grid.add_random_obstacles(obstacle_count, 
                                         self.snake.body,
                                         self.food.position)
        
        # Increase speed
        self.increase_speed()
        
        # Update high score
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
    
    def game_over(self, reason: str):
        """Handle game over state"""
        self.state = GameState.GAME_OVER
        
        # Update high score
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()
    
    def reset_game(self):
        """Reset game to initial state"""
        self.snake.reset()
        self.food.spawn_new(self.snake.body)
        self.grid.clear_obstacles()
        self.score = 0
        self.level = 1
        self.game_time = 0
        self.last_move_time = pygame.time.get_ticks()
        self.move_delay = 150
        self.snake.speed = 0.1
    
    def load_high_score(self) -> int:
        """Load high score from file"""
        try:
            if os.path.exists("snake_high_score.txt"):
                with open("snake_high_score.txt", "r") as f:
                    return int(f.read().strip())
        except:
            pass
        return 0
    
    def save_high_score(self):
        """Save high score to file"""
        try:
            with open("snake_high_score.txt", "w") as f:
                f.write(str(self.high_score))
        except:
            pass
    
    # MAIN GAME LOOP
    def run(self):
        """Execute main game loop"""
        while self.running:
            current_time = pygame.time.get_ticks()
            self.mouse_pos = pygame.mouse.get_pos()
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                elif event.type == pygame.KEYDOWN:
                    if self.state == GameState.GAMEPLAY:
                        if event.key == pygame.K_p:
                            self.state = GameState.PAUSED
                        elif event.key == pygame.K_ESCAPE:
                            self.state = GameState.START_MENU
                            self.reset_game()
                    
                    elif self.state == GameState.PAUSED:
                        if event.key == pygame.K_p:
                            self.state = GameState.GAMEPLAY
                        elif event.key == pygame.K_ESCAPE:
                            self.state = GameState.START_MENU
                            self.reset_game()
                    
                    elif self.state == GameState.START_MENU:
                        if event.key == pygame.K_SPACE:
                            self.state = GameState.GAMEPLAY
                            self.reset_game()
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    # Handle button clicks
                    if self.state == GameState.START_MENU:
                        if self.buttons['play']['rect'].collidepoint(self.mouse_pos):
                            self.state = GameState.GAMEPLAY
                            self.reset_game()
                        elif self.buttons['instructions']['rect'].collidepoint(self.mouse_pos):
                            self.state = GameState.INSTRUCTIONS
                        elif self.buttons['quit']['rect'].collidepoint(self.mouse_pos):
                            self.running = False
                    
                    elif self.state == GameState.GAME_OVER:
                        if self.buttons['restart']['rect'].collidepoint(self.mouse_pos):
                            self.state = GameState.GAMEPLAY
                            self.reset_game()
                        elif self.buttons['menu']['rect'].collidepoint(self.mouse_pos):
                            self.state = GameState.START_MENU
                            self.reset_game()
            
            # Update game state
            if self.state == GameState.GAMEPLAY:
                self.handle_input()
                self.update_gameplay(current_time)
                self.game_time += 1
            
            # Draw current screen
            if self.state == GameState.START_MENU:
                self.draw_start_menu()
            elif self.state == GameState.GAMEPLAY:
                self.draw_gameplay()
            elif self.state == GameState.GAME_OVER:
                self.draw_gameplay()  # Show game in background
                self.draw_game_over_screen()
            elif self.state == GameState.PAUSED:
                self.draw_gameplay()
                # Pause overlay
                overlay = pygame.Surface((self.SCREEN_WIDTH, self.SCREEN_HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                self.screen.blit(overlay, (0, 0))
                
                pause_panel = pygame.Rect(self.SCREEN_WIDTH//2 - 250, 250, 500, 200)
                self.draw_panel(pause_panel, 220, 20)
                
                pause_text = self.font_title.render("PAUSED", True, (255, 255, 100))
                self.screen.blit(pause_text, (self.SCREEN_WIDTH//2 - pause_text.get_width()//2, 280))
                
                continue_text = self.font_body.render("Press P to continue", True, self.COLORS['text'])
                self.screen.blit(continue_text, (self.SCREEN_WIDTH//2 - continue_text.get_width()//2, 350))
                
                menu_text = self.font_small.render("Press ESC to return to menu", True, self.COLORS['text_warning'])
                self.screen.blit(menu_text, (self.SCREEN_WIDTH//2 - menu_text.get_width()//2, 390))
            
            elif self.state == GameState.INSTRUCTIONS:
                self.draw_instructions_screen()
            
            # Update display
            pygame.display.flip()
            self.clock.tick(self.FPS)
        
        pygame.quit()
        sys.exit()

# GAME EXECUTION
if __name__ == "__main__":
    print("=" * 60)
    print("SNAKE: THE GARDEN ADVENTURE")
    print("=" * 60)
    print("Starting game...")
    game = SnakeGame()
    game.run()
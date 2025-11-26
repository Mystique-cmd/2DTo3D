import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from PIL import Image

# Initialize Pygame
pygame.init()
display = (800, 600)
pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
pygame.display.set_caption("3D Textured Cube")

# Setup OpenGL perspective
gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)
glTranslatef(0.0, 0.0, -5) # Move camera back

# Lighting
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)
glLightfv(GL_LIGHT0, GL_POSITION, (0, 1, 1, 0)) # Directional light
glLightfv(GL_LIGHT0, GL_AMBIENT, (0.2, 0.2, 0.2, 1))
glLightfv(GL_LIGHT0, GL_DIFFUSE, (0.8, 0.8, 0.8, 1))
glEnable(GL_COLOR_MATERIAL)
glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
glEnable(GL_DEPTH_TEST)

# Cube vertices, normals, and texture coordinates
vertices = (
    (1, 1, 1),
    (1, 1, -1),
    (1, -1, -1),
    (1, -1, 1),
    (-1, 1, 1),
    (-1, -1, -1),
    (-1, -1, 1),
    (-1, 1, -1)
)

normals = (
    (0, 0, 1),  # Front
    (0, 0, -1), # Back
    (0, 1, 0),  # Top
    (0, -1, 0), # Bottom
    (1, 0, 0),  # Right
    (-1, 0, 0)  # Left
)

# Faces and their corresponding normals and texture coordinates
# Each tuple represents (vertex_index, normal_index)
cube_faces_data = (
    # Front face (+Z)
    ((0, 0), (3, 0), (6, 0), (4, 0)),
    # Back face (-Z)
    ((1, 1), (7, 1), (5, 1), (2, 1)),
    # Top face (+Y)
    ((0, 2), (4, 2), (7, 2), (1, 2)),
    # Bottom face (-Y)
    ((3, 3), (2, 3), (5, 3), (6, 3)),
    # Right face (+X)
    ((0, 4), (1, 4), (2, 4), (3, 4)),
    # Left face (-X)
    ((4, 5), (6, 5), (5, 5), (7, 5))
)

tex_coords = (
    (0, 0),
    (1, 0),
    (1, 1),
    (0, 1)
)

def check_gl_error(message):
    error = glGetError()
    if error != GL_NO_ERROR:
        print(f"OpenGL Error ({message}): {error}")
        return True
    return False

def load_texture(path):
    try:
        image = Image.open(path)
        print(f"Texture opened: {path}, Mode: {image.mode}, Size: {image.size}")
    except FileNotFoundError:
        print(f"Error: Texture file not found at {path}")
        return 0
    except Exception as e:
        print(f"Error opening texture {path}: {e}")
        return 0
    
    image = image.transpose(Image.FLIP_TOP_BOTTOM)
    
    if image.mode != "RGB":
        image = image.convert("RGB")
        print(f"Texture converted to RGB, new mode: {image.mode}")

    ix, iy = image.size
    image_data = image.tobytes("raw", "RGB", 0, -1) 
    
    texture_id = glGenTextures(1)
    print(f"Generated texture ID: {texture_id}")
    if not texture_id:
        print("OpenGL Error: Failed to generate texture ID")
        return 0
    
    glBindTexture(GL_TEXTURE_2D, texture_id)
    check_gl_error("glBindTexture")
    
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    check_gl_error("glTexParameteri")
    
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, ix, iy, 0, GL_RGB, GL_UNSIGNED_BYTE, image_data)
    check_gl_error("glTexImage2D")
        
    return texture_id

def draw_cube():
    glBegin(GL_QUADS)
    for face_data in cube_faces_data:
        for i, (vertex_idx, normal_idx) in enumerate(face_data):
            glNormal3fv(normals[normal_idx])
            glTexCoord2fv(tex_coords[i])
            glVertex3fv(vertices[vertex_idx])
    glEnd()
    check_gl_error("draw_cube")

def main():
    texture_id = load_texture("texture.png")
    if texture_id == 0:
        print("Failed to load texture. Exiting.")
        pygame.quit()
        quit()
    print(f"Texture loaded successfully with ID: {texture_id}")
        
    glEnable(GL_TEXTURE_2D)
    check_gl_error("glEnable(GL_TEXTURE_2D)")

    # Camera rotation and movement variables
    rotation_x, rotation_y = 0, 0
    camera_distance = 5
    
    # Mouse state for rotation
    mouse_down = False
    last_mouse_pos = None

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            
            if event.type == MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_down = True
                    last_mouse_pos = event.pos
            elif event.type == MOUSEBUTTONUP:
                if event.button == 1:
                    mouse_down = False
                    last_mouse_pos = None
            elif event.type == MOUSEMOTION and mouse_down:
                current_mouse_pos = event.pos
                if last_mouse_pos:
                    dx, dy = current_mouse_pos[0] - last_mouse_pos[0], current_mouse_pos[1] - last_mouse_pos[1]
                    rotation_y += dx * 0.5
                    rotation_x += dy * 0.5
                    last_mouse_pos = current_mouse_pos
            
            if event.type == MOUSEBUTTONDOWN and event.button == 4:
                camera_distance = max(2, camera_distance - 0.5)
            elif event.type == MOUSEBUTTONDOWN and event.button == 5:
                camera_distance += 0.5

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        check_gl_error("glClear")

        glLoadIdentity()
        
        glTranslatef(0.0, 0.0, -camera_distance)
        glRotatef(rotation_x, 1, 0, 0)
        glRotatef(rotation_y, 0, 1, 0)
        check_gl_error("Transformations")
        
        glBindTexture(GL_TEXTURE_2D, texture_id)
        check_gl_error("glBindTexture in main loop")
        
        # Verify texture is actually bound
        bound_texture = glGetIntegerv(GL_TEXTURE_BINDING_2D)
        if bound_texture != texture_id:
            print(f"Warning: Expected texture ID {texture_id} to be bound, but {bound_texture} is bound.")
        
        draw_cube()
        
        pygame.display.flip()
        pygame.time.wait(10)

if __name__ == "__main__":
    main()

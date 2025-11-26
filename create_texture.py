from PIL import Image
import numpy as np

def create_simple_texture(filename="texture.png", size=(128, 128)):
    # Create a blank white image
    img_array = np.zeros((*size, 3), dtype=np.uint8)
    img_array[:,:] = [255, 255, 255] # White background

    # Draw a red square in the center
    center_x, center_y = size[0] // 2, size[1] // 2
    square_size = size[0] // 4
    start_x = center_x - square_size // 2
    end_x = center_x + square_size // 2
    start_y = center_y - square_size // 2
    end_y = center_y + square_size // 2
    
    img_array[start_y:end_y, start_x:end_x] = [255, 0, 0] # Red square

    # Draw a blue border
    img_array[0:5, :] = [0, 0, 255]
    img_array[-5:, :] = [0, 0, 255]
    img_array[:, 0:5] = [0, 0, 255]
    img_array[:, -5:] = [0, 0, 255]


    img = Image.fromarray(img_array, 'RGB')
    img.save(filename)
    print(f"Created {filename}")

if __name__ == "__main__":
    create_simple_texture()

import cv2
import os
import numpy as np
import random


import re
def get_angle(input_string):

 # example input_string = "rf50_pro.png"

  pattern = r'[A-Za-z](\d+)'

  # Use re.search to find the match
  match = re.search(pattern, input_string)

  # Check if a match is found
  if match:
    # Extract the number from the match
    number = match.group(1)
    print(f"The extracted number is: {number}")
  else:
    print("No match found.")

  return int(number)

import random
random.seed(3)
def crop_image_random(img, num_crops=110, crop_size=(400, 300)):
    """
    Crop the input image randomly into multiple parts.

    Args:
    - img: Input image
    - num_crops: Number of random crops to generate
    - crop_size: Size of the cropped parts

    Returns:
    - List of randomly cropped images
    """
    cropped_images = []
    crops=[]
    height, width = img.shape[:2]

    for _ in range(num_crops):
        start_x = random.randint(0, width - crop_size[0])
        start_y = random.randint(0, height - crop_size[1])
        crop = img[start_y:start_y+crop_size[1], start_x:start_x+crop_size[0]]
        cropped_images.append(crop)

    return cropped_images

def compare_images_devide(test_image, train_images):
    """
    Compare the test image with multiple train images using template matching.

    Args:
    - test_image: Test image
    - train_images: List of train images

    Returns:
    - Best matching train image
    """
    best_match_image = None
    max_score = 0
    best_match_template=None
    for img in train_images:
        score_sum = 0
        train_image=read_img(img)
        train_gray = cv2.cvtColor(train_image, cv2.COLOR_BGR2GRAY)

        for crop_test in crop_image_random(test_image):
            crop_test_gray = cv2.cvtColor(crop_test, cv2.COLOR_BGR2GRAY)
            result = cv2.matchTemplate(train_gray, crop_test_gray, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
            score_sum += max_val

        if score_sum > max_score:
            max_score = score_sum
            best_match_image = img
            best_match_template=train_image

    return best_match_image,best_match_template
def find_best_match(imageRefpath, fft_image_to_compute):
    # Read the reference pattern and test image
    imageRefpath=preprocess_image(imageRefpath)
    # processe the reference image
    fft_img_ref =fuzzy_low_pass(imageRefpath)
    def read_img(img, center=False):


        if center:
            img = center_crop(img, (500, 300))

        _, thresholded = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        morph_ellipse = cv2.getStructuringElement(shape=cv2.MORPH_ELLIPSE, ksize=(5, 5))
        dilation_img = cv2.dilate(thresholded, kernel=morph_ellipse, iterations=1)
        opening_img = cv2.morphologyEx(dilation_img, cv2.MORPH_OPEN, morph_ellipse)

        cnts = cv2.findContours(opening_img.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cnts = imutils.grab_contours(cnts)
        if(len(cnts)==0):
            img = cv2.circle(img, (0, 0), int(6), [255, 255, 255], -1)
            return img 
        cnts = contours.sort_contours(cnts)[0]

        star_centers = []
        for contour in cnts:
            M = cv2.moments(contour)
            if M["m00"] != 0:
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                star_centers.append((float(cX), float(cY)))

        for i, c in enumerate(star_centers):
            cx, cy = c
            img = cv2.circle(img, (int(cx), int(cy)), int(6), [255, 255, 255], -1)

        return img

    # Read the test image
    test_img = read_img(fft_image_to_compute, center=True)

    # Initialize variables to store the best match result
    best_match_score = float('-inf')
    best_match_image = None
    best_image = ''


    template = read_img(fft_img_ref)

        # Apply template matching
    res = cv2.matchTemplate(test_img, template, cv2.TM_CCOEFF_NORMED)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)


    return max_val
def main(frame):
    # Load test image and train images
    
    
    test_image_path = read_img(frame)
    template_image_paths = list(refrence_dict.keys())

    # Compare test image with train images
    best_match_image,best_match_template = compare_images_devide(test_image_path, template_image_paths)
    print(best_match_image)
    # Display the best matching image
    if best_match_image is not None:
        cv2_imshow(test_image_path)
        cv2_imshow( best_match_template)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    else:
        print("No matching image found.")

cap = cv2.VideoCapture('fl2.mp4')


while (cap.tread()):
    ret,frame=cap.read()
    main(frame)

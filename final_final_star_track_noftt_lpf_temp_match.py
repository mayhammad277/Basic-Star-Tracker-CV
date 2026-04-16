import numpy as np
import cv2 
from PIL import Image, ImageEnhance 
from PIL import ImageFilter
from collections import Counter
from skimage.metrics import structural_similarity as ssim
import imutils
from imutils import * 
from imutils import contours
from skimage import measure
#here my approach should be using template matching after first preprocessing croping the image to the meaningful part ,fuzzy lpfs

    
def obj_data_imp_lpf(frame):# this function is for solving thresholding problems by lpf 
    f=frame.copy()

    img = cv2.morphologyEx(f, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51)))
    cnts, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    center = None

    cntsSorted = list(reversed(sorted(cnts, key=lambda x: cv2.contourArea(x))))
    if(len(cntsSorted)==0):
       return f
    
    c =cntsSorted[0]
    ((x, y), radius) = cv2.minEnclosingCircle(c)
    M = cv2.moments(c)
    obj_width=radius
    if (M["m00"]==0 ):
        return f
    center = (int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"]))
    if cntsSorted and cv2.contourArea(cntsSorted[0]) > 1000.0 and cv2.contourArea(cntsSorted[0]) < 2000.0:
        #cv2.drawContours(frame, cntsSorted, 0, (0, 0, 255), 5)
        f=cv2.drawContours(f, cntsSorted, 0, (0, 0, 0), -1)
        return f
              
    else:
        return f


############################sec layer impaining we use it before going to star tracker 
def center_crop(img, dim):
    """
    Returns center cropped image
    Args:
    img: image to be center cropped
    dim: dimensions (width, height) to be cropped
    """
    width, height = img.shape[1], img.shape[0]

    # process crop width and height for max available dimension
    crop_width = dim[0] if dim[0] < img.shape[1] else img.shape[1]
    crop_height = dim[1] if dim[1] < img.shape[0] else img.shape[0]
    mid_x, mid_y = int(width / 2), int(height / 2)
    cw2, ch2 = int(crop_width / 2), int(crop_height / 2)
    crop_img = img[mid_y - ch2:mid_y + ch2, mid_x - cw2:mid_x + cw2]
    return crop_img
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
def is_grayscale(image):
    # If the image has 2 dimensions and only 1 channel, it's grayscale
    if len(image.shape) == 2 or (len(image.shape) == 3 and image.shape[2] == 1):
        return image
    else:
        # Convert to grayscale and return the result
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)



def crop_to_match_smaller(image1, image2):
    # Compare the heights of the two images
    if image1.shape[0] < image2.shape[0]:
        cropped_image2 = image2[:image1.shape[0], :]
        return image1, cropped_image2
    elif image1.shape[0] > image2.shape[0]:
        cropped_image1 = image1[:image2.shape[0], :]
        return cropped_image1, image2
    else:
        # Heights are the same, no need to crop
        return image1, image2
def crop_useless_parts(image):
    # Convert the image to grayscale
    #gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Threshold the image to get a binary mask of white pixels
    _, binary_mask = cv2.threshold(image, 127, 255, cv2.THRESH_BINARY)

    # Find the first white pixel from above and the last white pixel from below
    first_white_pixel_above = np.argmax(np.any(binary_mask, axis=1))
    last_white_pixel_below = binary_mask.shape[0] - np.argmax(np.any(binary_mask[::-1, :], axis=1))

    # Crop the image to remove useless dark parts
    cropped_image = image[first_white_pixel_above+15:last_white_pixel_below-15, :]

    return cropped_image

def fuzzy_low_pass(image):
    # Apply Gaussian blur to the image
    sigma=2.5
    blurred = cv2.GaussianBlur(image, (0, 0), sigma)

    # Calculate the fuzzy low-pass filter
    filtered_frame = cv2.addWeighted(image, 1.5, blurred, -0.5, 0)
    
 
    # Convert the filtered frame to grayscale for thresholding (you can use other color spaces if needed)
    gray_frame = cv2.cvtColor(filtered_frame, cv2.COLOR_BGR2GRAY)

    # Threshold the filtered frame (you can adjust the threshold value)
    _, thresholded_frame = cv2.threshold(gray_frame, 100, 255, cv2.THRESH_BINARY)
    thresholded_frame=obj_data_imp_lpf(thresholded_frame) #used here as a secnd layer impainting

    # Display the result
    #cv2.imshow("Original Frame", frame)

    #cropped_result = crop_useless_parts(thresholded_frame) #uncomment when u wanna use other functions like compare template---
    #cv2.imshow("Filtered Frame", thresholded_frame)
    #cv2.imshow("cropped Frame", cropped_result)     
    return  thresholded_frame

def call_dim(image_temp):
     lower_white = np.array([0, 8, 0], dtype=np.uint8)
     upper_white = np.array([255, 255, 255], dtype=np.uint8) #pascals omes thats why o cpmmented out the hsv

     mask1 = cv2.inRange(image_temp, lower_white, upper_white)   
     return mask1 


def obj_data_imp(frame):# 
    f=frame.copy()
    mask1=call_dim(f)
    img = cv2.adaptiveThreshold(mask1, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 101, 12)
    img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51)))
    cnts, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    center = None
    tracker=None


        

 
    cntsSorted = list(reversed(sorted(cnts, key=lambda x: cv2.contourArea(x))))
    c =cntsSorted[0]
    ((x, y), radius) = cv2.minEnclosingCircle(c)
    M = cv2.moments(c)
    obj_width=radius
    
    center = (int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"]))
    if cntsSorted and cv2.contourArea(cntsSorted[0]) > 1000.0:
        #cv2.drawContours(frame, cntsSorted, 0, (0, 0, 255), 5)
        return cv2.drawContours(f, cntsSorted, 0, (0, 0, 0), -1)
              
    else:
        return None 

def preprocess_image(image):
    
    # get image if string else assure it is greyscale
    if(isinstance(image, str)):
        cimg = cv2.imread(image, cv2.IMREAD_COLOR)
   
    else:
            cimg = image




    return cimg

# input image(grey scale) or path (take colored), output normalized magitude pectrum
def preprocess_cimg(image): # same as above but to handle colored image
    
    # Load the image(if path -> color, if it is a string -> grey scale it if not)
    if (isinstance(image, str)):
        cimg = cv2.imread(image, cv2.IMREAD_COLOR)
      
    else:
            cimg = image        



    return cimg


# input reference images for specific angle and image to test
def compare_images(imageRefpath, fft_image_to_compute):
    
    imageRefpath=preprocess_image(imageRefpath)
    # processe the reference image
    fft_img_ref =fuzzy_low_pass(imageRefpath)
    fft_img_ref, fft_image_to_compute = crop_to_match_smaller(fft_img_ref, fft_image_to_compute)

    cv2.imshow("filltered ref ", fft_img_ref)
    cv2.imshow("filltered test ", fft_image_to_compute)

    # Compare the preprocessed images using SSIM
    ssi_index, _ = ssim(fft_img_ref, fft_image_to_compute, full=True, data_range=1.0)
    


    return (ssi_index)


def compare_templates(imageRefpath, fft_image_to_compute):
    # Read the reference pattern and test image
    imageRefpath=preprocess_image(imageRefpath)
    # processe the reference image
    fft_img_ref =fuzzy_low_pass(imageRefpath)
    fft_img_ref, fft_image_to_compute = crop_to_match_smaller(fft_img_ref, fft_image_to_compute)
    ##############thats for the images we take from ref dict to comare (the above ) fft_image_to_compute is the test
    #cv2.imshow("filltered ref ", fft_img_ref)
    #cv2.imshow("filltered test ", fft_image_to_compute)
    
    #fft_img_ref=is_grayscale(fft_img_ref)
    #fft_image_to_compute=is_grayscale(fft_image_to_compute)
    # Apply template matching
    result = cv2.matchTemplate(fft_image_to_compute, fft_img_ref, cv2.TM_CCOEFF_NORMED)
    _, max_score, _, max_loc = cv2.minMaxLoc(result)

    # Extract the coordinates of the match
    top_left = max_loc
    bottom_right = (top_left[0] + fft_img_ref.shape[1], top_left[1] + fft_img_ref.shape[0])

    # Draw a rectangle around the matched region (optional)
    matched_image = cv2.cvtColor(fft_image_to_compute, cv2.COLOR_GRAY2BGR)
    cv2.rectangle(matched_image, top_left, bottom_right, (0, 255, 0), 2)

    # Display the result (optional)
    #cv2.imshow('Matched Image', matched_image)
 

    return  max_score


def compare_images_orb(imageRefpath, fft_image_to_compute):
    # Convert images to grayscale
    imageRefpath=preprocess_image(imageRefpath)
    # processe the reference image
    fft_img_ref =fuzzy_low_pass(imageRefpath)
    #fft_img_ref, fft_image_to_compute = crop_to_match_smaller(fft_img_ref, fft_image_to_compute)

    cv2.imshow("filltered ref ", fft_img_ref)

    # Initialize ORB detector
    orb = cv2.ORB_create(nfeatures=1000, nlevels=8, scoreType=cv2.ORB_FAST_SCORE)

    # Find the keypoints and descriptors with ORB
    keypoints1, descriptors1 = orb.detectAndCompute(fft_img_ref, None)
    keypoints2, descriptors2 = orb.detectAndCompute(fft_image_to_compute, None)

    # Create BFMatcher (Brute Force Matcher)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

    # Match descriptors
    matches = bf.match(descriptors1, descriptors2)

    # Sort them in ascending order of distance
    matches = sorted(matches, key=lambda x: x.distance)
 
    # Draw matches


    # Calculate a similarity score based on the number of matches
    similarity_score = len(matches) / min(len(keypoints1), len(keypoints2))

    return  similarity_score
    
    

# input path of image to test
def calculate_camera_pose(fft_image_to_compute):
    
    # gives array of reference images + angles -> ref_dic[image] = angle
    ref_dict = estimate_camera_pose_switch()

    # declare variable as dict class
    #ncc_ang = dict()
    ssim_ang = dict()

    # Test each angle and find the one with the maximum MSE (img = path to images, angle = angle to the path)
    for img,angle in ref_dict.items():
        '''
        try:
            ssi = compare_images(img, fft_image_to_compute)
            # get the structural symilarity for each angle
            ssim_ang[str(angle)] = ssi
            #ncc_ang[str(angle)] = ncc
        
        # If image not right return 0
        except:
            #ncc_ang[str(angle)] = 0
            ssim_ang[str(angle)] = 0
        '''

        
        ssi=find_best_match(img, fft_image_to_compute) #use find best match or compare templates
        ssim_ang[str(angle)]=ssi
         #ncc_ang[str(angle)]=ncc
    
    #print('ncc_ang',ncc_ang)
    #print('ssim_ang',ssim_ang)
   
    #best_angle=min(mse_ang, key=mse_ang.get)
    ss3 = Counter(ssim_ang)
    #ncc3=Counter(ncc_ang)
   
    ####################################best 3 
    best_ss3 = ss3.most_common(3)
    #best_ncc3 = ncc3.most_common(3)
   
    ##########################################
    best_ss=max(ssim_ang, key=ssim_ang.get)
    #best_ncc=max(ncc_ang, key=ncc_ang.get)

    angle_p=int(best_ss)+10
    angle_m=int(best_ss)-10


    return best_ss,best_ss3,angle_p,angle_m


# return array of reference angles but with the path of the image (in string) as position in array 
def estimate_camera_pose_switch():

    #path to folder of images 
    path='../sky_with_angles6/N'
    
    # Get all the angles from 0 to 360 with 10 increment
    angles_to_test = list(range(0, 360, 10))
    # Save an array with String name and angle as value
    ref_dict = {}
    
    # for eache angle load the reference image
    for angle in angles_to_test:
        # print path of images for each angle used
        # print('path', path + str(angle) +'/rf' + str('0') + '.png')

        # saves array of angles but with string location 
        ref_dict[path + str(angle) + '/rf' + str('0') + '.png'] = angle    #+str('0')+'.png']=angle

    return ref_dict
    #some trial main

'''
cap = cv2.VideoCapture("fl2.mp4")
success, frame = cap.read()
while (cap.read()):
    
    #telemetry =  give_tele(to_tele)
    ret,frame=cap.read()

    # if frame is read correctly ret is True
    if not ret:
        print("Can't receive frame (stream end?). Exiting ...")
    

    frame=cv2.resize(frame,(640,480))
    #returned=obj_data_imp(frame)


   
    pathToImageToCompute=frame
    #pathToImageToCompute='testN180.png'
    #cimg=obj_data_imp(frame)
    #that the test img processing procedure --------------------------------
    pathToImageToCompute=preprocess_cimg(pathToImageToCompute)
    cimg=fuzzy_low_pass(pathToImageToCompute)


    fft_img_to_compute=cimg


    best_ss,best_ss3,angle_p,angle_m = calculate_camera_pose(fft_img_to_compute)
    print('estimated angle of rotation angle  ss', best_ss)

    if cv2.waitKey(1) & 0xFF == ord('a'):
        break
# Release the video capture object
cap.release()

# Close all windows
cv2.destroyAllWindows()    
'''    

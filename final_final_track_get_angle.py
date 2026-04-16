import cv2
import time
import numpy as np 
import math
'''
cap = cv2.VideoCapture("fl.mp4")
success, frame = cap.read()

#its just the drw_cnts_f without the main 
   
angle_dist=[55555,55555]
to_tele={'ang_deb':0,'dist_deb':0,'constellation':dict()}# where const inthe constellation 
get_orient=True
detect=True
on_flag=True
deb_found=False
'''
global  Known_distance
global Known_width
 
Known_distance=20
Known_width=3.50

camera_matrix=np.matrix([[518.44908591   ,0.,         302.26592821]
 ,[  0.       ,  519.66649631 ,256.34121381]
 ,[  0.      ,     0.     ,      1.        ]])
distortion_coefficients=  np.array([ 0.18257231,  0.49761989,  0.01245612, -0.02142999, -2.67077594])


def pixel_distance_to_meters(pixel_distance, real_worldX, focal_length):
    # Calculate the distance in meters
    distance_meters = (pixel_distance - real_worldX) / focal_length
    return distance_meters

def pixels_to_realworld(pixel_distance, focal_length):
    obj_real_width=3.50
    real_world_distance = (pixel_distance * obj_real_width) / focal_length
    return real_world_distance

def pixels_to_realworld_angle(pixel_angle,camera_matrix):
    fov=62
    focal_length = np.mean([camera_matrix[0, 0], camera_matrix[1, 1]])
    real_world_angle = np.degrees(2 * np.arctan((pixel_angle / 2) / focal_length))  / fov
    return real_world_angle
    
    
def distance(x1, y1, x2, y2):
    return np.sqrt((x1 - x2)**2 + (y1 - y2)**2)
def get_angle_m(center,frame):
        image_width = frame.shape[1]
        image_length=frame.shape[0]
        p1_x,p1_y=center[0],center[1]
        p2=(int(image_width / 2), int(image_length / 2))
        p2_x,p2_y=p2[0],p2[1]
    
        hypotenuse = distance(p1_x, p1_y, p2_x, p2_y)

        vertical = distance(p2_x, p2_y, p2_x, p1_y)
        if(p1_x<p2_x):
            
            angle =-1* np.degrees(np.arccos(vertical/hypotenuse))#*180.0/math.pi
        else:
            angle=np.degrees(np.arccos(vertical/hypotenuse))#*180.0/math.pi
        true_angle=pixels_to_realworld_angle(image_width,angle)
        print('real world angle',true_angle,'pixel angle',angle)
        return true_angle

def get_angle_PH(center,frame,camera_matrix):
        image_width = frame.shape[1]
        image_length=frame.shape[0]
        p1_x,p1_y=center[0],center[1]
        p2=(int(image_width / 2), int(image_length / 2))
        p2_x,p2_y=p2[0],p2[1]
        focal_length = np.mean([camera_matrix[0, 0], camera_matrix[1, 1]])
        x_distance=(p1_x-p2_x)
        real_world_distance=pixels_to_realworld(x_distance, focal_length)
        angle=np.degrees(np.arctan(x_distance/focal_length))
        if(p1_x<p2_x):
            
            angle =-1*angle
        return angle 
def get_angle_PV(center,frame,camera_matrix):
        image_width = frame.shape[1]
        image_length=frame.shape[0]
        p1_x,p1_y=center[0],center[1]
        p2=(int(image_width / 2), int(image_length / 2))
        p2_x,p2_y=p2[0],p2[1]
        focal_length = np.mean([camera_matrix[0, 0], camera_matrix[1, 1]])
        y_distance=(p1_y-p2_y)
        real_world_distance=pixels_to_realworld(y_distance, focal_length)
        angle=np.degrees(np.arctan(y_distance/focal_length))
        if(p1_x<p2_x):

            angle =-1*angle



        return angle
        
        
        
        return angle
def pixel_to_realworld_angle(pixel_angle, image_width):
    sensor_width=3.04
    fov=62
    # Calculate angular resolution per pixel
    angular_resolution = fov / image_width
    
    # Convert pixel angle to real-world angle
    realworld_angle = pixel_angle * angular_resolution
    
    return realworld_angle
def distance(x1, y1, x2, y2):
    return np.sqrt((x1 - x2)**2 + (y1 - y2)**2)
def get_angle_m(center,frame):
        image_width=frame.shape[1]
        image_length=frame.shape[0]
        p1_x,p1_y=center[0],center[1]
        p2=(int(image_width / 2), int(image_length / 2))
        p2_x,p2_y=p2[0],p2[1]
    
        hypotenuse = distance(p1_x, p1_y, p2_x, p2_y)

        vertical = distance(p2_x, p2_y, p2_x, p1_y)
        if(p1_x<p2_x):
            
            angle =-1* np.degrees(np.arccos(vertical/hypotenuse))#*180.0/math.pi
        else:
            angle=np.degrees(np.arccos(vertical/hypotenuse))#*180.0/math.pi
        real_world_angle=pixel_to_realworld_angle(angle, image_width)
        return real_world_angle
###############################
def get_angle(frame, bbox,center):
    # Get the center of the tracked contour
    (x, y, w, h) = bbox
    contour_center = (int(x + w / 2), int(y + h / 2))
    contour_center=center
    # Get the center of the image
    image_center = (int(frame.shape[1] / 2), int(frame.shape[0] / 2))

    # Calculate the horizontal angle
    angle = np.degrees(np.arctan2(contour_center[1] - image_center[1], contour_center[0] - image_center[0]))

    return angle
def get_angle_h(frame, bbox,  focal_length_pixels,center):
    # Get the center of the tracked contour
    fov_degrees=62
    #(x, y, w, h) = bbox
    #contour_center = (int(x + w / 2), int(y + h / 2))
    contour_center=center 
    # Get the center of the image
    image_center = (int(frame.shape[1] / 2), int(frame.shape[0] / 2))

    # Calculate the horizontal angle in the range [0, 360] degrees
    pixel_angle = np.arctan2(contour_center[1] - image_center[1], contour_center[0] - image_center[0])
    #pixel_angle = (pixel_angle + 2 * np.pi) % (2 * np.pi)  # Convert negative angles to positive

    # Calculate the field of view (FOV) in radians
    fov_radians = np.radians(fov_degrees)

    # Calculate the physical distance from the camera to the object (assuming a flat surface)
    distance_pixels = focal_length_pixels / (2 * np.tan(fov_radians / 2)) / np.tan(fov_radians / 2 - pixel_angle)

    # Calculate the horizontal angle based on the distance
    horizontal_angle = np.degrees(np.arctan2(contour_center[0] - image_center[0], distance_pixels))

    return pixel_angle


def dynamic_treshholding(img):

    # split image into 3 chanels
    bgr_planes = cv2.split(img)
    assert (len(bgr_planes)>2)
    # Only take green color chanel
    img_green = bgr_planes[1]

    #get size of img
    height = np.size(img_green, 0)
    width = np.size(img_green, 1)

    #init array for histogram
    grey_hist = np.zeros(256)
    
    #fill histogram
    for y in range(0, height):
        for x in range(0, width):
            grey_hist[img_green[y, x]] += 1
    
    # take 10 percent of the brithest color
    percentage_treshhold = width * height * 0.995
    
    # set variables for getting positon of 99% of colors
    sum_grey = 0
    count = 0



    # get color and return the rigth treshhold
    for i in grey_hist:
        sum_grey += i

        if(sum_grey > percentage_treshhold):
            return np.array([0, count, 0], dtype = np.uint8) 
        count += 1
def call_dim(image_temp):
     lower_white = np.array([0, 10, 0], dtype=np.uint8)
     upper_white = np.array([255, 255, 255], dtype=np.uint8) #pascals omes thats why o cpmmented out the hsv

     mask1 = cv2.inRange(image_temp, lower_white, upper_white)   
     return mask1 

def call_pasc(image_temp):
     lower_white=dynamic_treshholding(image_temp)
     upper_white = np.array([255, 255, 255], dtype=np.uint8) #pascals omes thats why o cpmmented out the hsv

     mask1 = cv2.inRange(image_temp, lower_white, upper_white)   
     return mask1 


def obj_data(frame,status,Focal_length_found):
    mask1=call_pasc(frame)
    img = cv2.adaptiveThreshold(mask1, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 101, 12)
    img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (51, 51)))
    cnts, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    center = None
    tracker=None

		# find the largest contour in the mask, then use
		# it to compute the minimum enclosing circle and
		# centroid
        

 
    cntsSorted = list(reversed(sorted(cnts, key=lambda x: cv2.contourArea(x))))
    if( len(cntsSorted)==0):
        return (555,555)
    else:
            c =cntsSorted[0]
            ((x, y), radius) = cv2.minEnclosingCircle(c)
            M = cv2.moments(c)
            obj_width=radius
            if (M["m00"]==0 ):
                return (555,555)
            
            center = (int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"]))
            if cntsSorted and cv2.contourArea(cntsSorted[0]) > 1000.0 and cv2.contourArea(cntsSorted[0]) < 15000.0:
                cv2.drawContours(frame, cntsSorted, 0, (0, 0, 255), 5)
                #cv2.circle(frame, (int(x), int(y)), int(radius),(255, 0, 0), 3)
                cv2.circle(frame, center, 7, (0, 255, 0), -1)
                if tracker is None:
                            bbox = (int(x - radius), int(y - radius), int(radius * 2), int(radius * 2))
                            tracker = cv2.TrackerKCF_create()
                            tracker.init(frame, bbox)
                else:
                            # Update the tracker with the new bounding box
                            success, bbox = tracker.update(frame)

                            # Check if the update was successful
                if (frame.shape!=0):
                                # Draw bounding box
                                (x, y, w, h) = tuple(map(int, bbox))
                                cv2.rectangle(frame, (int(x), int(y)), (int(x) + w, int(y) + h), (255, 0, 0), 2)
                                #angle=get_angle(frame, bbox,center)
                                #angle=get_angle_m(center,frame)
                                angle=get_angle_PH(center,frame,camera_matrix)-2 
                                pitch_angle=get_angle_PV(center,frame,camera_matrix)-2

                                #print(angle_2,'here is a trial angle')
                                #angle=get_angle_h(frame, bbox,  Focal_length_found,center)
                obj_width=radius*2
                return obj_width,angle,pitch_angle 
    return (555,555)
  



def Distance_finder(Focal_Length, Known_width, obj_width_in_frame,frame):
    distance = (Known_width * Focal_Length)/obj_width_in_frame
    '''
    #angle_rad = 2 * np.arctan((obj_width_in_frame / 2) / Focal_Length)
    #angle_deg = np.degrees(angle_rad)
    fov_radians = 2 * np.arctan2(obj_width_in_frame, (2 * Focal_Length))
    image_width_pixels = frame.shape[1]
    # Calculate the yaw angle based on the apparent size of the object
    yaw_angle = (obj_width_in_frame / image_width_pixels - 0.5) * fov_radians
    yaw_angle_degrees = np.degrees(yaw_angle)
    '''
    return distance


#global angle_dist=() moved to star command 
def get_values(angle_dist,Distance,angle):
    angle_dist[0]=round(Distance,2)
    angle_dist[1]=round(angle,2)
    

def Focal_Length_Finder(Known_distance, real_width, width_in_rf_image):

    focal_length = (width_in_rf_image * Known_distance) / real_width
    return focal_length
'''
status='dim'
Focal_length_found=1372.074
ref_image = cv2.imread("rf3.png")
ref_image_obj_width,ref_angle = obj_data(ref_image,status,Focal_length_found)
Focal_length_found = Focal_Length_Finder(Known_distance, Known_width, ref_image_obj_width)
print('fl',Focal_length_found )
cv2.imshow("ref_image", ref_image)

##############main()

if( not cap.isOpened()):
     print('no video input')
     pass 
while (cap.read()):
    
    #telemetry =  give_tele(to_tele)
    ret,frame=cap.read()

    # if frame is read correctly ret is True
    if not ret:
        print("Can't receive frame (stream end?). Exiting ...")
        break
    

    frame=cv2.resize(frame,(640,480))
    obj_width_in_frame,obj_angle=obj_data(frame,status,Focal_length_found)
    if obj_width_in_frame != 0:
       #print(Focal_length_found,'in new star command hello')
       Distance = Distance_finder(Focal_length_found, Known_width, obj_width_in_frame,frame)
       cv2.putText(frame, f"Distance: {round(Distance,2)} CM", (30, 35),cv2.FONT_HERSHEY_COMPLEX, 0.6, (255,0,0), 2)

       cv2.putText(frame, f"angle: {round(obj_angle,2)} deg", (45, 50),cv2.FONT_HERSHEY_COMPLEX, 0.6, (255,0,0), 2)
       
       if cv2.waitKey(1) == ord('a'):
           print ("pressed a")

           break
       cv2.imshow("FRAME",frame)            

       get_values(angle_dist,Distance,obj_angle) 
       if (no_object(angle_dist,detect)):
           print('i cant see any object , plz ur disturbing my peace ')
'''

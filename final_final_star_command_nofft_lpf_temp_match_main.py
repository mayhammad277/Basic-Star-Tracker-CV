from final_final_track_get_angle import *
from final_final_star_track_noftt_lpf_temp_match import *
from final_pi_stm import *
#here are some gloabls ----------------------------------------------------------------------------######################### 
'''
try:
    cap=cv2.VideoCapture(0)
except:
'''
cap = cv2.VideoCapture('fl3.mp4')    
###########################some globals  
global angle_dist,to_tele,get_orient,detect,status
angle_dist=[555,555] #thats approximate and should be changed by the program ____________check for that 
to_tele={'ang_deb':0,'dist_deb':0,'constellation':dict()}# where const inthe constellation 
get_orient=True
detect=False



#############################
status='dim'
Focal_length_found=900 # thats approximate and should be changed by the program ____________check for that 
ref_image = cv2.imread("rf3.png")
ref_image_obj_width,ref_angle = obj_data(ref_image,status,Focal_length_found)
Focal_length_found = Focal_Length_Finder(Known_distance, Known_width, ref_image_obj_width)
cv2.imshow("ref_image", ref_image)


def give_tele(to_tele):
    str_debris_ang = "dang," + str(to_tele['ang_deb']) + ","
    str_debris_dis = "dist," + str(to_tele['dist_deb']) + ","
    str_star_camera = "scam," + str(to_tele['constellation'])
    checksum = len(str_debris_ang + str_debris_dis + str_star_camera)
    str_checksum = ",x," + str(checksum + len(str(checksum)) + 3)
    telemetry = (str_debris_ang + str_debris_dis + str_star_camera + str_checksum).encode('utf-8')     # -> checksum length 
    return telemetry
def no_object(angle_dist,detect):
    dist=angle_dist[0]
    
    angle=angle_dist[1]    
    
    if(dist>60 or angle>60 or angle<-60or dist< Known_distance-15or dist>Known_distance+15 ):
        print('object not found')
        detect==False
        angle_dist=[555,555]
        return True        
    else :
        return False     
        
        
def main_command(angle_dist,to_tele,get_orient,detect,status):
    if( not cap.isOpened()):
         print('no video input')
         pass 
    while (cap.read()):
        focus =Focal_length_found ###########here the program adapts the focus watch out ------------
        angle_dist_copy=angle_dist.copy() # changes during the program 
        telemetry =  give_tele(to_tele)
        ret,frame=cap.read()

        # if frame is read correctly ret is True
        if not ret:
            print("Can't receive frame (stream end?). Exiting ...")
            break 

        frame=cv2.resize(frame,(640,480))
        if(detect):
            f=frame.copy()
            obj_width_in_frame,obj_angle=obj_data(f,status,focus)      
            Distance = Distance_finder(Focal_length_found, Known_width, obj_width_in_frame,f)
            get_values(angle_dist_copy,Distance,obj_angle)
            if obj_width_in_frame != 0:
                
            #print(Focal_length_found,'in new star command hello')

                if (no_object(angle_dist_copy,detect)):
                   print('i cant see any object , plz ur disturbing my peace ')
                   get_values(angle_dist_copy,555,555) 
                    
                   cv2.putText(f, f"Distance: {round(angle_dist_copy[0],2)} CM", (30, 35),cv2.FONT_HERSHEY_COMPLEX, 0.6, (255,0,0), 2)

                   cv2.putText(f, f"angle: {round(angle_dist_copy[1],2)} deg", (45, 50),cv2.FONT_HERSHEY_COMPLEX, 0.6, (255,0,0), 2)             
                

           

                
                cv2.putText(f, f"Distance: {round(angle_dist_copy[0],2)} CM", (30, 35),cv2.FONT_HERSHEY_COMPLEX, 0.6, (255,0,0), 2)

                cv2.putText(f, f"angle: {round(angle_dist_copy[1],2)} deg", (45, 50),cv2.FONT_HERSHEY_COMPLEX, 0.6, (255,0,0), 2)


                cv2.imshow("FRAME",f) 
            

        else:
            get_values(angle_dist_copy,555,555)  
            
           ######## new_star_track mains)) 
           #pathToImageToCompute = 'sky_with_angles5/testN330.png'# should be frame .......lets check this later 
        
           
           
           ##cimg = get_circle_Hough(pathToImageToCompute)

        pathToImageToCompute=frame
        #pathToImageToCompute='testN260.png'

        #cimg=obj_data_imp(frame)
        #that the test img processing procedure 
        pathToImageToCompute=preprocess_cimg(pathToImageToCompute)
        cimg=fuzzy_low_pass(pathToImageToCompute)
        fft_img_to_compute=cimg
        cv2.imshow("REturned ", cimg)


           #best_ss,best_ss3,angle_p,angle_m = calculate_camera_pose(fft_img_to_compute) thats tooo redunant 
     
               
               
               
           #################################### calling the star tracker functions in the main to compute if flags are on or off 
          
        if(get_orient==True and detect==True) :

           prev_k=None
           best_ss,best_ss3,angle_p,angle_m = calculate_camera_pose(cimg)
           print('estimated angle of rotation angle  ss', best_ss)

           print(get_closest_key(prev_k, best_ss3))
           if(prev_k==None):
               prev_k=best_ss      
           print (best_ss3 ,angle_dist)
               
           print('hey this is my telemetry -------------------------------------------#',telemetry)
        elif(get_orient==True and detect==False) :
           
           prev_k=None
           best_ss,best_ss3,angle_p,angle_m = calculate_camera_pose(cimg)
           print('estimated angle of rotation angle  ss', best_ss)

           print(get_closest_key(prev_k, best_ss3))
           if(prev_k==None):
               prev_k=best_ss 

               angle_dist=[555,555]
           print (best_ss3 ,angle_dist) # no values for angles or distance       

           print('hey this is my telemetry -------------------------------------------#',telemetry)            
        elif(get_orient==False and detect==True) : 
     
               best_ss3={'555':555,'555':555,'555':555}
               print (best_ss3,angle_dist) 
              
               print('no star tracker for today come some other time -------------------------------------------#',telemetry)            
        
        
        elif(get_orient==False and detect==False):

               best_ss3={'555':555,'555':555,'555':555}
               angle_dist_copy=[555,555]
               print(' u didnt ask me to calculate anything, come some other time when u find something to ask ')
               print (best_ss3,555)
     
               
        else:
               detect==False
               angle_dist=[555,555]
        #fft_img_to_compute=cimg
        


        
            
        to_tele['constellation']=best_ss3
        to_tele['ang_deb']=angle_dist_copy[0]  
        to_tele['dist_deb']=angle_dist_copy[1]  
        if cv2.waitKey(1) == ord('a'):
           
           
            print ("pressed a")

            break                 
               
            print('hey this is final my telemetry -------------------------------------------#',telemetry)
           

            
            
    cap.release()
    cv2.destroyAllWindows()    

main_command(angle_dist,to_tele,get_orient,detect,status)        

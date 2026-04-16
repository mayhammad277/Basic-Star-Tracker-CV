import cv2
cap=cv2.VideoCapture(0)
i=154
while True:
     ret,frame=cap.read()
     frame=cv2.resize(frame,(640,480))
     cv2.imshow('FRAME',frame)

     #frame=cv2.imwrite('/home/bora3i/opencv-distance/sky/rf'+str(i)+'.png',frame)
     i+=1
     if cv2.waitKey(1) == ord('a'):
        print ("pressed a")
        
        break
        
cap.release()
cv2.destroyAllWindows()

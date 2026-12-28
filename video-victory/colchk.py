import cv2,numpy as np,sys
a=cv2.imread('work/src.jpg');b=cv2.imread(sys.argv[1])
A=cv2.GaussianBlur(a,(0,0),2)
o=cv2.SIFT_create(4000);k1,d1=o.detectAndCompute(a,None);k2,d2=o.detectAndCompute(b,None)
g=[m for m,n in cv2.BFMatcher().knnMatch(d1,d2,k=2) if m.distance<.7*n.distance]
H,i=cv2.findHomography(np.float32([k1[m.queryIdx].pt for m in g]),np.float32([k2[m.trainIdx].pt for m in g]),cv2.RANSAC,3)
print('inliers',i.sum(),'scale x/y',H[0,0]/H[1,1])
w=cv2.GaussianBlur(cv2.warpPerspective(b,np.linalg.inv(H),(a.shape[1],a.shape[0])),(0,0),2)
for n,(x,y) in dict(body=(480,480),low=(600,1750),handle=(930,1100),logo=(370,1070),cap=(450,330),pink=(255,1400),orange=(330,1600),tag=(480,1210),dark=(560,650)).items():
    print(n,A[y-4:y+5,x-4:x+5].mean((0,1))[::-1].round(),w[y-4:y+5,x-4:x+5].mean((0,1))[::-1].round())

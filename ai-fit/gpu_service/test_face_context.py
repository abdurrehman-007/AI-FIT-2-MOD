import copy,unittest
from types import SimpleNamespace
import numpy as np
from PIL import Image
from face_context import stable_face_context
from pose_geometry import pose_difference


class FaceContextTests(unittest.TestCase):
    def setUp(self):
        self.points=[SimpleNamespace(x=.5,y=.5,visibility=1.,presence=1.) for _ in range(33)]
        for i in (0,9,10):self.points[i].y=.1
        self.points[9].x=.47;self.points[10].x=.53
        self.points[11].x=.3;self.points[12].x=.7
        self.points[11].y=self.points[12].y=.2
        self.points[23].y=self.points[24].y=.6
        self.image=Image.fromarray(np.random.default_rng(5).integers(0,256,(400,300,3),dtype=np.uint8))

    def test_same_face_pixels_fix_context_only_landmark_jitter(self):
        after=copy.deepcopy(self.points)
        after[9].y=after[10].y=.075
        self.assertTrue(pose_difference(self.points,after,self.image.size,'upper')['neck_changed'])
        fixed=stable_face_context(self.points,after,self.image,self.image.copy())
        self.assertFalse(pose_difference(self.points,fixed,self.image.size,'upper')['neck_changed'])
        self.assertEqual(after[9].y,.075)
        self.assertIs(fixed[11],after[11])

    def test_real_shoulder_drop_is_still_rejected(self):
        after=copy.deepcopy(self.points);after[11].y=after[12].y=.24
        fixed=stable_face_context(self.points,after,self.image,self.image.copy())
        self.assertTrue(pose_difference(self.points,fixed,self.image.size,'upper')['neck_changed'])

    def test_changed_face_pixels_cannot_pin_anchors(self):
        after=copy.deepcopy(self.points);after[9].y=after[10].y=.075
        changed=self.image.copy();changed.paste('white',(140,30,160,50))
        self.assertIs(stable_face_context(self.points,after,self.image,changed),after)

    def test_missing_source_or_size_mismatch_preserves_original_check(self):
        self.assertIs(stable_face_context(self.points,self.points,None,self.image),self.points)
        self.assertIs(stable_face_context(self.points,self.points,self.image,Image.new('RGB',(200,200))),self.points)

    def test_unreliable_source_face_does_not_override_detector(self):
        after=copy.deepcopy(self.points);self.points[0].visibility=.1
        self.assertIs(stable_face_context(self.points,after,self.image,self.image),after)


if __name__=='__main__':unittest.main()

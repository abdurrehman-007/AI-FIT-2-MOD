import unittest
import numpy as np
from PIL import Image
from bottom_shade import restore_bottom_shade


class BottomShadeTests(unittest.TestCase):
    def setUp(self):
        self.garment=Image.new('RGB',(120,120),(48,79,71))
        self.garment.info['garment_silhouette']=Image.new('L',(120,120),255)
        self.image=Image.new('RGB',(120,120),(0,33,22))
        self.labels=np.zeros((120,120),np.uint8)
        self.labels[25:105,20:92]=9
        mask=np.zeros((120,120),np.uint8)
        mask[35:110,15:95]=255
        self.mask=Image.fromarray(mask)
    def render(self):
        return restore_bottom_shade(self.image,self.garment,self.mask,lambda _:self.labels)
    def test_only_confident_editable_trouser_pixels_are_lightened(self):
        out=np.asarray(self.render());original=np.asarray(self.image)
        np.testing.assert_array_equal(out[:35],original[:35])
        np.testing.assert_array_equal(out[:,100:],original[:,100:])
        self.assertTrue(out[50,50,1]>original[50,50,1])
        self.assertLess(out[50,50,1],79)
    def test_balanced_shade_wrong_hue_and_print_are_unchanged(self):
        for color in [(49,80,71),(65,3,4)]:
            self.image=Image.new('RGB',(120,120),color)
            self.assertIs(self.render(),self.image)
        self.image=Image.new('RGB',(120,120),(0,33,22))
        self.garment.paste('yellow',(0,40,120,50))
        self.assertIs(self.render(),self.image)
    def test_no_worn_or_explicitly_patterned_reference(self):
        for key,value in [('worn_reference',True),('plain_surface',False)]:
            self.garment.info[key]=value
            self.assertIs(self.render(),self.image)
            del self.garment.info[key]

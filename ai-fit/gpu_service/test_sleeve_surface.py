import unittest
from types import SimpleNamespace
import numpy as np
from PIL import Image
from sleeve_surface import contrasting_sleeves

class SleeveSurfaceTests(unittest.TestCase):
 def test_plain_black_reference_rejects_grey_sleeves_but_keeps_dark_ones(self):
  g=Image.new('RGB',(100,150),(25,25,25));g.info['garment_silhouette']=Image.new('L',g.size,255)
  p=[SimpleNamespace(x=.5,y=.5,visibility=1.,presence=1.) for _ in range(33)]
  for e,w,x in ((13,15,.25),(14,16,.75)):
   p[e].x=p[w].x=x;p[e].y=.4;p[w].y=.85
  mask=Image.new('L',g.size,255)
  grey=Image.new('RGB',g.size,(145,145,145))
  self.assertEqual(contrasting_sleeves(grey,g,p,mask),[15,16])
  self.assertEqual(contrasting_sleeves(g,g,p,mask),[])
  self.assertEqual(contrasting_sleeves(grey,g,p,Image.new('L',g.size)),[])
 def test_contrasting_reference_and_hidden_arms_are_excluded(self):
  g=Image.new('RGB',(100,150),(25,25,25));g.paste('grey',(0,30,30,140));g.info['garment_silhouette']=Image.new('L',g.size,255)
  p=[SimpleNamespace(x=.25,y=.4,visibility=0.,presence=0.) for _ in range(33)]
  self.assertEqual(contrasting_sleeves(g,g,p,Image.new('L',g.size,255)),[])

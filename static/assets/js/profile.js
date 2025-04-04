// profile.js

$(document).ready(function () {
    $.each($('[name="message[]"]'), function(){
      Toast.fire({
        icon: $(this).data('tags'),
        title: $(this).val(),
      });
    })
    $(".update-data").each(function () {
      $(this).modalForm({ formURL: $(this).data("form-url") });
    });
  });
  
  (function($) {
      "use strict";
    
      /* Image Preview Handler */
      function handleImageSelect(input) {
        const originalSrc = $('#avatar-preview').attr('src');
        
        if (input.files && input.files[0]) {
          const file = input.files[0];
          
          if (!file.type.startsWith('image/')) {
            alert('Please select an image file');
            input.value = '';
            return;
          }
    
          const reader = new FileReader();
          reader.onload = function(e) {
            $('#avatar-preview').attr('src', e.target.result);
            $('#deleteImage').show();
          };
          reader.readAsDataURL(file);
        }
      }
    
      /* Document Ready Handler */
      $(function() {
        // Image handling initialization
        const $avatarPreview = $('#avatar-preview');
        const originalImage = $avatarPreview.attr('src');
        
        // File input change handler
        $('#fileInput').on('change', function() {
          handleImageSelect(this);
        });
    
        // Delete image handler
        $('#deleteImage').on('click', function(e) {
          e.preventDefault();
          $avatarPreview.attr('src', originalImage);
          $('#fileInput').val('');
          $(this).hide();
        });
    
        // Toast notifications initialization
        $('[name="message[]"]').each(function() {
          Toast.fire({
            icon: $(this).data('tags'),
            title: $(this).val()
          });
        });
    
        // Modal form initialization
        $('.update-data').each(function() {
          $(this).modalForm({
            formURL: $(this).data('form-url')
          });
        });
      });
    
    })(jQuery);